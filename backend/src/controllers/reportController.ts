// SEWA XAI — backend/src/controllers/reportController.ts
import { Request, Response, NextFunction } from 'express';
import { prisma } from '../utils/prismaClient';
import { generateVLMReport } from '../services/aiService';
import { createFHIRDiagnosticReport, createFHIRObservation } from '../services/fhirService';
import { decryptFhirAuthConfig } from '../utils/integrationSecrets';
import { recordIntegrationDelivery } from '../services/integrationDeliveryService';
import { sendHL7ORU } from '../services/hl7Service';
import { sendDicomSRToPacs } from '../services/pacsService';
import { decryptPacsAuthConfig, decryptHl7Config } from '../utils/integrationSecrets';
import { auditLog } from '../utils/audit';
import { AppError } from '../utils/AppError';
import { io } from '../index';
import { generateClinicalPDF } from '../services/reportGenerationService';
import { snapshotReportVersion } from '../services/reportVersionService';
import { logger } from '../utils/logger';
import { config } from '../config/env';

// POST /api/v1/reports/generate/:scanId
export async function generateReport(req: Request, res: Response, next: NextFunction) {
  try {
    const { tenantId, id: userId } = req.user!;
    const { scanId } = req.params;
    const { templateId } = req.body;

    const scan = await prisma.scan.findFirst({ where: { id: scanId, tenantId }, include: { aiResult: true } });
    if (!scan) throw new AppError('Scan not found', 404);
    if (!scan.aiResult) throw new AppError('AI result not available yet. Try again shortly.', 422);

    // Call VLM Report Generator (Python FastAPI)
    const vlm = await generateVLMReport(scanId, tenantId);

    // Upsert report record
    const report = await prisma.report.upsert({
      where: { scanId },
      update: { findings: vlm.findings, impression: vlm.impression, technique: vlm.technique, fullText: vlm.fullText, vlmGenerated: true, vlmVersion: 'vlm-v1.8.0', status: 'draft', updatedAt: new Date() },
      create: { tenantId, scanId, authorId: userId, templateId: templateId || null, technique: vlm.technique, findings: vlm.findings, impression: vlm.impression, fullText: vlm.fullText, vlmGenerated: true, vlmVersion: 'vlm-v1.8.0', status: 'draft' },
    });

    await auditLog({ tenantId, userId, action: 'REPORT_GENERATED', entity: 'Report', entityId: report.id, metadata: { scanId, vlmVersion: 'vlm-v1.8.0' } });
    res.status(201).json({ report });
  } catch (err) { next(err); }
}

// POST /api/v1/reports/feedback/:scanId — ACI Feedback Loop
export async function logFeedback(req: Request, res: Response, next: NextFunction) {
  try {
    const { tenantId, id: userId } = req.user!;
    const { scanId } = req.params;
    const { originalText, correctedText, source } = req.body;

    const feedback = await prisma.aCIFeedback.create({
      data: {
        scanId,
        userId,
        tenantId,
        originalText,
        correctedText,
        source
      }
    });

    res.json({ message: 'Feedback logged for ACI refinement', feedbackId: feedback.id });
  } catch (err) { next(err); }
}

// PATCH /api/v1/reports/:id
export async function updateReport(req: Request, res: Response, next: NextFunction) {
  try {
    const { tenantId, id: userId } = req.user!;
    const { id } = req.params;
    const { technique, findings, impression, recommendation, fullText } = req.body;

    const existing = await prisma.report.findFirst({ where: { id, tenantId } });
    if (!existing) throw new AppError('Report not found', 404);
    if (existing.status === 'approved') throw new AppError('Cannot modify a signed report. An addendum must be created instead.', 403);

    await snapshotReportVersion(id, userId, 'Pre-edit snapshot');

    const report = await prisma.report.update({
      where: { id },
      data: { technique, findings, impression, recommendation, fullText, editedByHuman: true, status: 'draft' },
    });
    await auditLog({ tenantId, userId, action: 'REPORT_EDITED', entity: 'Report', entityId: id });
    res.json({ report });
  } catch (err) { next(err); }
}

// POST /api/v1/reports/:id/sign — Final sign & approve
export async function signReport(req: Request, res: Response, next: NextFunction) {
  try {
    const { tenantId, id: userId, role } = req.user!;
    if (!['radiologist', 'admin', 'superadmin'].includes(role)) throw new AppError('Only radiologists can sign reports', 403);

    const { id } = req.params;
    const report = await prisma.report.findFirst({ where: { id, tenantId }, include: { scan: { include: { patient: { include: { user: true } }, tenant: true } } } });
    if (!report) throw new AppError('Report not found', 404);
    if (report.status === 'approved') throw new AppError('Report already signed', 409);

    // Safety gate (audit E-13/N30): a scan still flagged for human review by
    // the AI pipeline (HIGH_UNCERTAINTY / METACOGNITION_FAIL / modality
    // escalation) must not be signed without an explicit acknowledgment of
    // that flag. This makes the sign action a conscious human review rather
    // than an accidental bypass of the safety gate.
    if (report.scan.requiresHumanReview) {
      const acknowledge = (req as any).body?.acknowledgeReview === true;
      if (!acknowledge) {
        throw new AppError(
          `Scan ${report.scanId} is still flagged for human review` +
          (report.scan.humanReviewReason ? ` (${report.scan.humanReviewReason})` : '') +
          '. Signing is blocked until the review flag is acknowledged: ' +
          'release it via the review workflow, or pass acknowledgeReview: true after reviewing the scan.',
          403,
        );
      }
      await auditLog({
        tenantId, userId, action: 'REVIEW_ACKNOWLEDGED_ON_SIGN', entity: 'Scan', entityId: report.scanId,
        metadata: { reason: report.scan.humanReviewReason ?? null, reportId: id },
      });
    }

    await snapshotReportVersion(id, userId, 'Signed version');

    const signed = await prisma.report.update({
      where: { id },
      data: { status: 'approved', signedAt: new Date(), signedBy: userId },
    });

    // Generate Final High-Fidelity Report (Feature 36)
    await generateClinicalPDF(id).catch(e => logger.warn(`[ReportGen] Failed for ${id}: ${e.message}`));

    await prisma.scan.update({
      where: { id: report.scanId },
      // Signing is the terminal human review — clear the AI safety flag so the
      // scan leaves the review worklist.
      data: { status: 'reported', requiresHumanReview: false, humanReviewReason: null },
    });

    // FHIR Integration (Feature 4) — R4 Compliance
    let fhirId: string | null = null;
    try {
      const scanWithAI = await prisma.scan.findUnique({ 
        where: { id: report.scanId }, 
        include: { aiResult: true, patient: { include: { user: true } } } 
      });
      const tenant = (await (prisma as any).tenant?.findUnique?.({ where: { id: tenantId }, select: { fhirBaseUrl: true, fhirAuthEncrypted: true } })) || null;
      let capturedFhir: any = null;
      const fhirOpts = { baseUrl: (tenant as any)?.fhirBaseUrl || report.scan?.tenant?.fhirBaseUrl || null, auth: await decryptFhirAuthConfig((tenant as any)?.fhirAuthEncrypted), capture: (env: any) => { capturedFhir = env; } };

      if (scanWithAI?.aiResult) {
        const obsId = await createFHIRObservation(scanWithAI, scanWithAI.aiResult, fhirOpts as any);
        fhirId = await createFHIRDiagnosticReport(signed, scanWithAI, obsId ? [obsId] : [], fhirOpts as any);
      } else {
        fhirId = await createFHIRDiagnosticReport(signed, report.scan, [], fhirOpts as any);
      }
      await recordIntegrationDelivery({ tenantId, type: 'FHIR_DIAGNOSTIC_REPORT', status: fhirId ? 'success' : 'failed', target: fhirOpts.baseUrl || null, requestId: signed.id, externalId: fhirId, scanId: report.scanId, reportId: signed.id, replayPayload: capturedFhir, lastError: fhirId ? null : 'FHIR write returned no id (check config/auth)', metadata: { hasObservation: Boolean(scanWithAI?.aiResult) } });
    } catch (e: any) {
      logger.warn(`[FHIR] Sync failed during signing: ${e.message}`);
      await recordIntegrationDelivery({ tenantId, type: 'FHIR_DIAGNOSTIC_REPORT', status: 'failed', target: report.scan?.tenant?.fhirBaseUrl || null, requestId: signed.id, scanId: report.scanId, reportId: signed.id, lastError: e.message });
    }
    if (fhirId) await prisma.report.update({ where: { id }, data: { fhirDiagnosticReportId: fhirId } });

    // HL7v2 ORU dispatch (Feature 9)
    const tenantHl7 = (await (prisma as any).tenant?.findUnique?.({ where: { id: tenantId }, select: { hl7ConfigEncrypted: true } })) || null;
    const hl7ConfigResolved = await decryptHl7Config((tenantHl7 as any)?.hl7ConfigEncrypted);
    let capturedHl7: any = null;
    const hl7Runtime = { ...hl7ConfigResolved, capture: (env: any) => { capturedHl7 = env; } };
    const hl7Id = await sendHL7ORU({ ...report.scan, ...signed, endpoint: report.scan.tenant?.hl7Endpoint }, hl7Runtime as any).catch((e: any): null => { logger.warn(`HL7 ORU failed: ${e.message}`); return null; });
    if (hl7Id) await prisma.report.update({ where: { id }, data: { hl7OruMessageId: hl7Id } });
    await recordIntegrationDelivery({ tenantId, type: 'HL7_ORU', status: hl7Id ? 'success' : 'failed', target: report.scan.tenant?.hl7Endpoint || null, requestId: signed.id, externalId: hl7Id, scanId: report.scanId, reportId: signed.id, replayPayload: capturedHl7, lastError: hl7Id ? null : 'HL7 send failed or no ACK' });

    // PACS DICOMweb STOW-RS Structured Report write-back (non-blocking)
    const tenantPacs = (await (prisma as any).tenant?.findUnique?.({ where: { id: tenantId }, select: { pacsAuthEncrypted: true } })) || null;
    const pacsAuth = await decryptPacsAuthConfig((tenantPacs as any)?.pacsAuthEncrypted);
    const pacsSrSopUid = await sendDicomSRToPacs(signed, report.scan, pacsAuth as any, hl7ConfigResolved.pacsMtls as any).catch((e: any): null => { logger.warn(`PACS SR write-back failed: ${e.message}`); return null; });
    await recordIntegrationDelivery({ tenantId, type: 'PACS_STOW_SR', status: pacsSrSopUid ? 'success' : 'failed', target: report.scan.tenant?.pacsEndpoint || null, requestId: signed.id, externalId: pacsSrSopUid, scanId: report.scanId, reportId: signed.id, lastError: pacsSrSopUid ? null : 'PACS STOW-RS write failed (check DICOMweb endpoint/auth)' });

    // Notify patient (Feature 6)
    io.to(`tenant:${tenantId}`).emit('report:signed', { reportId: id, scanId: report.scanId });

    // Send WhatsApp/SMS alert (only if patient and user exist)
    if (report.scan.patient?.user?.phone) {
      const { sendNotification } = await import('../services/notificationService');
      await sendNotification({
        to: report.scan.patient.user.phone,
        priority: 'urgent',
        subject: 'Your SEWA XAI Report is Ready',
        body: `Hello ${report.scan.patient.user.firstName}, your clinical report from ${report.scan.tenant.name} is now available in your patient portal. View it here: ${config.FRONTEND_URL}/portal/scans/${report.scanId}`
      }).catch(e => logger.warn(`[Notify] Patient alert failed: ${e.message}`));
    }

    await auditLog({ tenantId, userId, action: 'REPORT_SIGNED', entity: 'Report', entityId: id, metadata: { fhirId, hl7Id, pacsSrSopUid } });
    res.json({ report: signed, fhirDiagnosticReportId: fhirId, hl7OruMessageId: hl7Id, pacsSrSopUid });
  } catch (err) { next(err); }
}

// GET /api/v1/reports
export async function listReports(req: Request, res: Response, next: NextFunction) {
  try {
    const { tenantId, role, id: userId } = req.user!;
    const { status, page = '1', limit = '20' } = req.query as Record<string, string>;
    const where: any = { tenantId };
    if (status) where.status = status;
    if (role === 'radiologist') where.authorId = userId; // doctors see their own

    const [reports, total] = await Promise.all([
      prisma.report.findMany({
        where, take: parseInt(limit), skip: (parseInt(page) - 1) * parseInt(limit),
        orderBy: { createdAt: 'desc' },
        include: { scan: { select: { modality: true, bodyPart: true, priority: true, patient: { include: { user: { select: { firstName: true, lastName: true } } } } } }, author: { select: { firstName: true, lastName: true } } },
      }),
      prisma.report.count({ where }),
    ]);
    res.json({ reports, total, page: parseInt(page), pages: Math.ceil(total / parseInt(limit)) });
  } catch (err) { next(err); }
}

// GET /api/v1/reports/:id
export async function getReport(req: Request, res: Response, next: NextFunction) {
  try {
    const { tenantId } = req.user!;
    const report = await prisma.report.findFirst({
      where: { id: req.params.id, tenantId },
      include: {
        scan: { include: { aiResult: true, patient: { include: { user: { select: { id: true, firstName: true, lastName: true, email: true, status: true } } } }, annotations: true } },
        author: { select: { firstName: true, lastName: true, speciality: true, licenseNumber: true } },
        template: true,
        secondOpinions: { include: { assignedTo: { select: { firstName: true, lastName: true } } } },
      },
    });
    if (!report) throw new AppError('Report not found', 404);
    res.json(report);
  } catch (err) { next(err); }
}

// GET /api/v1/reports/:id/download
export async function downloadReport(req: Request, res: Response, next: NextFunction) {
  try {
    const { id } = req.params;
    const { tenantId } = req.user!;
    const report = await prisma.report.findUnique({
      where: { id },
      include: { scan: { include: { tenant: true } } }
    });
    if (!report || report.tenantId !== tenantId) {
      throw new AppError('Report not found', 404);
    }
    if (!report.pdfUrl) {
      const url = await generateClinicalPDF(id);
      if (!url) throw new AppError('Failed to generate report', 500);
      return res.redirect(url);
    }
    res.redirect(report.pdfUrl);
  } catch (err) {
    next(err);
  }
}
