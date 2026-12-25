import { prisma } from '../utils/prismaClient';
import { logger } from '../utils/logger';
import { decryptFhirAuthConfig, decryptHl7Config, decryptPacsAuthConfig } from '../utils/integrationSecrets';
import { createFHIRDiagnosticReport, createFHIRImagingStudy, replayFHIRResource } from './fhirService';
import { sendHL7ORU, sendHL7ORM, sendHL7RawMessage } from './hl7Service';
import { sendDicomSRToPacs } from './pacsService';
import { decodeReplayPayload, markDeliveryFailure, markDeliverySuccess, type ReplayEnvelope } from './integrationDeliveryService';

let timer: NodeJS.Timeout | null = null;
let running = false;

async function loadTenant(tenantId: string) {
  return await prisma.tenant.findUnique({
    where: { id: tenantId },
    select: { fhirBaseUrl: true, hl7Endpoint: true, pacsEndpoint: true, fhirAuthEncrypted: true, pacsAuthEncrypted: true, hl7ConfigEncrypted: true } as any,
  }) as any;
}

async function replayEnvelope(envelope: ReplayEnvelope, row: any, tenant: any, hl7Config: any): Promise<string | null> {
  const fhirOpts = { baseUrl: row.target || tenant.fhirBaseUrl || null, auth: await decryptFhirAuthConfig(tenant.fhirAuthEncrypted) };
  if (envelope.protocol === 'FHIR_R4') {
    return await replayFHIRResource(envelope, fhirOpts as any, row.requestId || row.id);
  }
  if (envelope.protocol === 'HL7_MLLP') {
    return await sendHL7RawMessage(envelope.message, envelope.endpoint || row.target || tenant.hl7Endpoint, hl7Config as any);
  }
  if (envelope.protocol === 'DICOM_STOW_RS') {
    throw new Error('DICOM_STOW_RS uses reference-based replay; no raw binary envelope is persisted');
  }
  throw new Error(`Unsupported replay protocol: ${(envelope as any)?.protocol}`);
}

async function processOne(row: any) {
  const tenant = await loadTenant(row.tenantId);
  if (!tenant) throw new Error('Tenant not found');
  // Idempotency guard: if a newer successful delivery exists for same logical message, skip.
  if (row.requestId && row.payloadHash) {
    const dup = await (prisma as any).integrationDelivery.findFirst({ where: { tenantId: row.tenantId, type: row.type, requestId: row.requestId, payloadHash: row.payloadHash, status: 'success', id: { not: row.id } } });
    if (dup) { await markDeliverySuccess(row.id, dup.externalId || undefined, { retried: true, deduped: true, duplicateOf: dup.id }); return; }
  }

  const hl7Config = await decryptHl7Config(tenant.hl7ConfigEncrypted);
  const envelope: ReplayEnvelope | null = decodeReplayPayload(row.payloadEncrypted);

  // Exact encrypted payload replay (covers arbitrary FHIR resources and HL7 messages, including HL7_ADT).
  if (envelope && envelope.protocol !== 'DICOM_STOW_RS') {
    const externalId = await replayEnvelope(envelope, row, tenant, hl7Config);
    if (!externalId) throw new Error(`${envelope.protocol} replay failed or returned no identifier`);
    await markDeliverySuccess(row.id, externalId, { retried: true, replayMode: 'encrypted_payload' });
    return;
  }

  if (row.type === 'PACS_STOW_SR') {
    if (!row.reportId) throw new Error('Missing reportId for PACS retry');
    const report = await prisma.report.findUnique({ where: { id: row.reportId }, include: { scan: { include: { tenant: true, patient: { include: { user: true } }, aiResult: true } } } });
    if (!report) throw new Error('Report not found');
    const sop = await sendDicomSRToPacs(report, report.scan, await decryptPacsAuthConfig(tenant.pacsAuthEncrypted) as any, hl7Config.pacsMtls as any);
    if (!sop) throw new Error('PACS STOW-RS send failed');
    await markDeliverySuccess(row.id, sop, { retried: true, replayMode: 'reference' });
    return;
  }

  if (row.type === 'HL7_ORU') {
    if (!row.reportId) throw new Error('Missing reportId for HL7 retry');
    const report = await prisma.report.findUnique({ where: { id: row.reportId }, include: { scan: { include: { tenant: true, patient: { include: { user: true } } } } } });
    if (!report) throw new Error('Report not found');
    const hl7Id = await sendHL7ORU({ ...report.scan, ...report, endpoint: tenant.hl7Endpoint || (report.scan as any)?.tenant?.hl7Endpoint }, hl7Config as any);
    if (!hl7Id) throw new Error('HL7 send failed or no ACK');
    await prisma.report.update({ where: { id: report.id }, data: { hl7OruMessageId: hl7Id } }).catch(() => {});
    await markDeliverySuccess(row.id, hl7Id, { retried: true, replayMode: 'reference' });
    return;
  }

  if (row.type === 'FHIR_DIAGNOSTIC_REPORT') {
    if (!row.reportId) throw new Error('Missing reportId for FHIR retry');
    const report = await prisma.report.findUnique({ where: { id: row.reportId }, include: { scan: { include: { aiResult: true, patient: { include: { user: true } }, tenant: true } } } });
    if (!report) throw new Error('Report not found');
    const fhirOpts = { baseUrl: tenant.fhirBaseUrl || (report.scan as any)?.tenant?.fhirBaseUrl || null, auth: await decryptFhirAuthConfig(tenant.fhirAuthEncrypted) };
    const fhirId = await createFHIRDiagnosticReport(report, report.scan, [], fhirOpts as any);
    if (!fhirId) throw new Error('FHIR write returned no id');
    await prisma.report.update({ where: { id: report.id }, data: { fhirDiagnosticReportId: fhirId } }).catch(() => {});
    await markDeliverySuccess(row.id, fhirId, { retried: true, replayMode: 'reference' });
    return;
  }

  if (row.type === 'FHIR_IMAGING_STUDY') {
    if (!row.scanId) throw new Error('Missing scanId for FHIR ImagingStudy retry');
    const scan = await prisma.scan.findUnique({ where: { id: row.scanId }, include: { tenant: true, patient: { include: { user: true } } } });
    if (!scan) throw new Error('Scan not found');
    const fhirOpts = { baseUrl: tenant.fhirBaseUrl || (scan as any)?.tenant?.fhirBaseUrl || null, auth: await decryptFhirAuthConfig(tenant.fhirAuthEncrypted) };
    const fhirId = await createFHIRImagingStudy(scan, fhirOpts as any);
    if (!fhirId) throw new Error('FHIR ImagingStudy write returned no id');
    await prisma.scan.update({ where: { id: scan.id }, data: { fhirImagingStudyId: fhirId } }).catch(() => {});
    await markDeliverySuccess(row.id, fhirId, { retried: true, replayMode: 'reference' });
    return;
  }

  if (row.type === 'HL7_ORM') {
    if (!row.scanId) throw new Error('Missing scanId for HL7 ORM retry');
    const scan = await prisma.scan.findUnique({ where: { id: row.scanId }, include: { tenant: true, patient: { include: { user: true } } } });
    if (!scan) throw new Error('Scan not found');
    const hl7Id = await sendHL7ORM({ ...scan, endpoint: tenant.hl7Endpoint || (scan as any)?.tenant?.hl7Endpoint }, hl7Config as any);
    if (!hl7Id) throw new Error('HL7 ORM send failed or no ACK');
    await prisma.scan.update({ where: { id: scan.id }, data: { hl7OrderId: hl7Id } }).catch(() => {});
    await markDeliverySuccess(row.id, hl7Id, { retried: true, replayMode: 'reference' });
    return;
  }

  // Unsupported replay type with no persisted envelope/reference => dead-letter/manual review.
  const err = new Error(`Retry not implemented for ${row.type} (no persisted replay payload or reference)`);
  (err as any).deadLetter = true;
  throw err;
}

export async function processIntegrationDeliveryRetries(limit = 10, tenantId?: string | null) {
  if (running) return { processed: 0, skipped: true };
  running = true;
  try {
    const now = new Date();
    const rows = await (prisma as any).integrationDelivery.findMany({
      where: { ...(tenantId ? { tenantId } : {}), status: 'retrying', OR: [{ nextRetryAt: null }, { nextRetryAt: { lte: now } }] },
      orderBy: [{ nextRetryAt: 'asc' }, { createdAt: 'asc' }],
      take: limit,
    });
    let processed = 0;
    for (const row of rows) {
      try {
        await processOne(row);
      } catch (err: any) {
        if ((err as any)?.deadLetter) {
          await (prisma as any).integrationDelivery.update({ where: { id: row.id }, data: { status: 'failed', attempts: (row.attempts || 0) + 1, lastError: (err.message || 'Retry failed').slice(0, 2000), lastAttemptAt: new Date(), nextRetryAt: null, metadata: { ...((row.metadata as any) || {}), deadLetter: true, manualReview: true, retried: true } } });
        } else {
          await markDeliveryFailure(row.id, err.message || 'Retry failed', (row.attempts || 0) + 1);
        }
        logger.warn(`[IntegrationRetry] failed ${row.id} (${row.type}): ${err.message}`);
      }
      processed++;
    }
    return { processed, skipped: false };
  } finally {
    running = false;
  }
}

export function startIntegrationRetryWorker() {
  if (timer) return;
  const intervalMs = Number(process.env.INTEGRATION_RETRY_INTERVAL_MS || 60_000);
  timer = setInterval(() => {
    processIntegrationDeliveryRetries().catch((e) => logger.warn(`[IntegrationRetryWorker] ${e.message}`));
  }, intervalMs);
  timer.unref?.();
  logger.info(`[IntegrationRetryWorker] started (${intervalMs}ms)`);
}
