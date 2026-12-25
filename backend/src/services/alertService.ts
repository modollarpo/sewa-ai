// SEWA XAI — src/services/alertService.ts
// Multi-channel clinical alert dispatch: FCM, WebSocket, Email, HL7 ORU^R01
// Stroke Code: + HL7 ADT^A02 + HL7 ORM^O01
// © 2026 SEWA XAI — a Storegrill Inc Ltd company. Registered in England & Wales (14581073).

import axios from 'axios';
import { prisma } from '../utils/prismaClient';
import { logger } from '../utils/logger';
import { auditLog } from '../utils/audit';
import { sendHL7ORU, sendHL7ADT, sendHL7ORM } from './hl7Service';
import { decryptHl7Config } from '../utils/integrationSecrets';
import { recordIntegrationDelivery } from './integrationDeliveryService';
import { sendFCMPush } from './fcmService';
import { sendEmail } from './emailService';
import { smsService } from './smsService';
import { config } from '../config/env';
import { io } from '../index';

const STROKE_CODE_CONDITIONS = new Set([
  'ICH', 'Ischemic Stroke', 'Hemorrhagic Stroke', 'Subarachnoid Hemorrhage',
  'LVO', 'Aortic Dissection', 'Massive PE',
]);

const TWILIO_ACCOUNT_SID = process.env.TWILIO_ACCOUNT_SID || '';
const TWILIO_AUTH_TOKEN  = process.env.TWILIO_AUTH_TOKEN  || '';
const TWILIO_FROM_NUMBER = process.env.TWILIO_FROM_NUMBER || config.AZURE_COMMUNICATION_SMS_NUMBER || '';
if (!TWILIO_ACCOUNT_SID) logger.warn('[Alert] TWILIO_ACCOUNT_SID not set — WhatsApp alerts will fail');

interface ClinicalUser {
  id: string;
  email: string | null;
  role: string;
  fcmTokens: string[];
  phone?: string | null;
  firstName?: string | null;
  lastName?: string | null;
}

interface AlertPayload {
  tenantId: string;
  scanId: string;
  aiResultId: string;
  urgency: 'CRITICAL' | 'URGENT' | 'NORMAL' | 'ROUTINE';
  primaryFinding: string;
  confidence: number;
  gradCamUrl?: string;
  doorToAlertMs: number;
}

interface AlertChannel {
  channel: string;
  status: 'delivered' | 'failed' | 'skipped';
  ms?: number;
  error?: string;
}

class AlertService {

  async dispatch(payload: AlertPayload): Promise<void> {
    const { tenantId, scanId, urgency, primaryFinding, confidence, gradCamUrl, doorToAlertMs } = payload;
    const dispatchStart = Date.now();
    const channels: AlertChannel[] = [];

    if (urgency === 'ROUTINE' || urgency === 'NORMAL') {
      // No immediate alert for non-urgent — worklist update already sent via WS
      logger.info(`[Alert] ${scanId}: ${urgency} — no active alert (worklist updated)`);
      return;
    }

    // Get tenant config and clinical users
    const [tenant, users, scan] = await Promise.all([
      prisma.tenant.findUnique({ where: { id: tenantId } }),
      prisma.user.findMany({
        where: { tenantId, role: { in: ['radiologist', 'doctor', 'admin'] }, status: 'active' },
        select: { id: true, email: true, role: true, fcmTokens: true, phone: true, firstName: true, lastName: true },
      }),
      prisma.scan.findUnique({
        where: { id: scanId },
        include: { patient: { select: { mrn: true, dateOfBirth: true, sex: true } } },
      }),
    ]);

    const radiologists = (users as unknown as ClinicalUser[]).filter(u => u.role === 'radiologist');
    const doctors = (users as unknown as ClinicalUser[]).filter(u => u.role === 'doctor');

    // ── 1. WebSocket (always first — fastest) ────────────────────────────
    const wsStart = Date.now();
    try {
      io.to(`tenant:${tenantId}`).emit('critical:alert', {
        scanId, urgency, primaryFinding, confidence,
        gradCamUrl, doorToAlertMs,
        timestamp: new Date().toISOString(),
      });
      channels.push({ channel: 'websocket', status: 'delivered', ms: Date.now() - wsStart });
    } catch (e: any) {
      channels.push({ channel: 'websocket', status: 'failed', error: e.message });
    }

    // ── 2–N: Parallel dispatch ────────────────────────────────────────────
    const parallelTasks: Promise<void>[] = [];

    // FCM Push Notifications
    const fcmTargets = [...radiologists, ...doctors].filter(u => u.fcmTokens.length > 0);
    if (fcmTargets.length > 0) {
      parallelTasks.push(
        this.sendFCM(fcmTargets, payload, channels),
      );
    }

    // Email
    const emailTargets = [...radiologists, ...doctors].filter(u => u.email);
    if (emailTargets.length > 0) {
      parallelTasks.push(
        this.sendEmailAlerts(emailTargets, payload, channels),
      );
    }

    // HL7 ORU^R01
    if (tenant?.hl7Endpoint) {
      parallelTasks.push(
        this.sendHL7Alert(scan, payload, tenant, channels),
      );
    }

    // WhatsApp (CRITICAL only)
    if (urgency === 'CRITICAL' && tenant?.whatsappEnabled) {
      const whatsappTargets = [...radiologists].filter(u => u.phone);
      if (whatsappTargets.length > 0) {
        parallelTasks.push(
          this.sendWhatsApp(whatsappTargets, payload, channels),
        );
      }
    }

    // SMS fallback (edge/Africa mode or WhatsApp fallback)
    if (urgency === 'CRITICAL' && tenant?.smsEnabled) {
      const smsTargets = [...radiologists, ...doctors.slice(0, 2)].filter(u => u.phone);
      if (smsTargets.length > 0) {
        parallelTasks.push(
          this.sendSMS(smsTargets, payload, channels),
        );
      }
    }

    await Promise.allSettled(parallelTasks);

    // ── Stroke Code ──────────────────────────────────────────────────────
    if (urgency === 'CRITICAL' && STROKE_CODE_CONDITIONS.has(payload.primaryFinding)) {
      await this.activateStrokeCode(scan, payload, tenant, channels);
    }

    const totalMs = Date.now() - dispatchStart;

    // ── Save alert record ────────────────────────────────────────────────
    await prisma.notification.createMany({
      data: users.map(u => ({
        userId: u.id, tenantId, type: urgency === 'CRITICAL' ? 'CRITICAL_ALERT' : 'URGENT_ALERT',
        title: `${urgency}: ${primaryFinding}`,
        message: `Confidence ${(confidence * 100).toFixed(0)}% · Door-to-alert ${doorToAlertMs}ms`,
        body: `Confidence ${(confidence * 100).toFixed(0)}% · Door-to-alert ${doorToAlertMs}ms`,
        scanId, aiResultId: payload.aiResultId,
        channels: channels.map(c => c.channel),
        read: false,
      })),
      skipDuplicates: true,
    });

    await auditLog({
      tenantId, userId: 'SYSTEM', action: 'ALERT_DISPATCHED',
      entity: 'Scan', entityId: scanId,
      metadata: { urgency, primaryFinding, confidence, channels, doorToAlertMs, totalMs },
    });

    logger.info(`[Alert] ${scanId}: ${urgency} dispatched via ${channels.map(c=>c.channel).join(', ')} in ${totalMs}ms`);
  }

  // ── FCM Push ────────────────────────────────────────────────────────────
  private async sendFCM(users: ClinicalUser[], payload: AlertPayload, channels: AlertChannel[]): Promise<void> {
    const start = Date.now();
    try {
      const tasks: Promise<void>[] = [];
      for (const u of users) {
        for (const token of u.fcmTokens) {
          tasks.push(
            sendFCMPush({
              token,
              title: `🚨 ${payload.urgency}: ${payload.primaryFinding}`,
              body: `Confidence ${(payload.confidence * 100).toFixed(0)}% · Tap to review scan`,
              data: { scanId: payload.scanId, urgency: payload.urgency, type: 'CRITICAL_ALERT' },
            })
          );
        }
      }
      await Promise.all(tasks);
      channels.push({ channel: 'fcm_push', status: 'delivered', ms: Date.now() - start });
    } catch (e: any) {
      channels.push({ channel: 'fcm_push', status: 'failed', error: e.message });
    }
  }

  // ── Email ───────────────────────────────────────────────────────────────
  private async sendEmailAlerts(users: ClinicalUser[], payload: AlertPayload, channels: AlertChannel[]): Promise<void> {
    const start = Date.now();
    try {
      await Promise.all(users.map(u =>
        sendEmail({
          to: u.email || '', name: `${u.firstName} ${u.lastName}`.trim(),
          subject: `🚨 ${payload.urgency} Alert — ${payload.primaryFinding}`,
          template: 'critical-alert',
          data: { ...payload, recipientName: u.firstName },
        })
      ));
      channels.push({ channel: 'email', status: 'delivered', ms: Date.now() - start });
    } catch (e: any) {
      channels.push({ channel: 'email', status: 'failed', error: e.message });
    }
  }

  // ── HL7 ORU^R01 ─────────────────────────────────────────────────────────
  private async sendHL7Alert(scan: any, payload: AlertPayload, tenant: any, channels: AlertChannel[]): Promise<void> {
    const start = Date.now();
    try {
      const t = await prisma.tenant.findUnique({ where: { id: payload.tenantId }, select: { hl7ConfigEncrypted: true } as any }) as any;
      const hl7Config = await decryptHl7Config(t?.hl7ConfigEncrypted);
      let capturedHl7: any = null;
      const hl7Runtime = { ...hl7Config, capture: (env: any) => { capturedHl7 = env; } };
      const id = await sendHL7ORU({
        ...scan, finding: payload.primaryFinding, urgency: payload.urgency,
        confidence: payload.confidence, endpoint: tenant.hl7Endpoint,
      }, hl7Runtime as any);
      await recordIntegrationDelivery({ tenantId: payload.tenantId, type: 'HL7_ORU', status: id ? 'success' : 'failed', target: tenant.hl7Endpoint || null, requestId: payload.scanId, externalId: id, scanId: payload.scanId, replayPayload: capturedHl7, lastError: id ? null : 'HL7 alert send failed', metadata: { source: 'alertService' } });
      channels.push({ channel: 'hl7_oru_r01', status: id ? 'delivered' : 'failed', ms: Date.now() - start, ...(id ? {} : { error: 'No ACK' }) as any });
    } catch (e: any) {
      await recordIntegrationDelivery({ tenantId: payload.tenantId, type: 'HL7_ORU', status: 'failed', target: tenant?.hl7Endpoint || null, requestId: payload.scanId, scanId: payload.scanId, lastError: e.message, metadata: { source: 'alertService' } });
      channels.push({ channel: 'hl7_oru_r01', status: 'failed', error: e.message });
    }
  }

  // ── WhatsApp ─────────────────────────────────────────────────────────────
  private async sendWhatsApp(users: ClinicalUser[], payload: AlertPayload, channels: AlertChannel[]): Promise<void> {
    const start = Date.now();
    try {
      const msg = `🚨 SEWA XAI CRITICAL ALERT\n*${payload.primaryFinding}*\nConfidence: ${(payload.confidence * 100).toFixed(0)}%\nScan: ${payload.scanId}\nOpen SEWA XAI to review.`;
      await Promise.all(users.map(u =>
        axios.post(
          `https://api.twilio.com/2010-04-01/Accounts/${TWILIO_ACCOUNT_SID}/Messages.json`,
          new URLSearchParams({ From: `whatsapp:${TWILIO_FROM_NUMBER}`, To: `whatsapp:${u.phone}`, Body: msg }),
          { auth: { username: TWILIO_ACCOUNT_SID!, password: TWILIO_AUTH_TOKEN! } }
        )
      ));
      channels.push({ channel: 'whatsapp', status: 'delivered', ms: Date.now() - start });
    } catch (e: any) {
      channels.push({ channel: 'whatsapp', status: 'failed', error: e.message });
    }
  }

  // ── SMS (edge/Africa fallback) ───────────────────────────────────────────
  private async sendSMS(users: ClinicalUser[], payload: AlertPayload, channels: AlertChannel[]): Promise<void> {
    const start = Date.now();
    try {
      const msg = `SEWA XAI CRITICAL: ${payload.primaryFinding} (${(payload.confidence * 100).toFixed(0)}%). Scan ${payload.scanId.slice(-8)}. Open app now.`;
      await Promise.all(users.map(u =>
        smsService.send(u.phone || '', msg)
      ));
      channels.push({ channel: 'sms', status: 'delivered', ms: Date.now() - start });
    } catch (e: any) {
      channels.push({ channel: 'sms', status: 'failed', error: e.message });
    }
  }

  // ── Stroke Code Activation ───────────────────────────────────────────────
  private async activateStrokeCode(scan: any, payload: AlertPayload, tenant: any, channels: AlertChannel[]): Promise<void> {
    logger.warn(`[STROKE CODE] Activating for scan ${payload.scanId} — ${payload.primaryFinding}`);

    const tasks: Promise<void>[] = [];

        // HL7 ADT^A02 ? transfer to stroke unit
    if (tenant?.hl7Endpoint) {
      tasks.push((async () => {
        const t = await prisma.tenant.findUnique({ where: { id: payload.tenantId }, select: { hl7ConfigEncrypted: true } as any }) as any;
        const hl7Config = await decryptHl7Config(t?.hl7ConfigEncrypted);
        let capturedHl7: any = null;
        const hl7Runtime = { ...hl7Config, capture: (env: any) => { capturedHl7 = env; } };
        const id = await sendHL7ADT({ patient: scan.patient, patientId: scan.patientId, destinationUnit: 'STROKE_UNIT', endpoint: tenant.hl7Endpoint }, hl7Runtime as any);
        await recordIntegrationDelivery({ tenantId: payload.tenantId, type: 'HL7_ADT', status: id ? 'success' : 'failed', target: tenant.hl7Endpoint, requestId: payload.scanId, externalId: id, scanId: payload.scanId, replayPayload: capturedHl7, lastError: id ? null : 'HL7 ADT send failed', metadata: { source: 'alertService.strokeCode' } });
        channels.push({ channel: 'hl7_adt_a02', status: id ? 'delivered' : 'failed', ...(id ? {} : { error: 'No ACK' }) as any });
      })().catch(async e => {
        await recordIntegrationDelivery({ tenantId: payload.tenantId, type: 'HL7_ADT', status: 'failed', target: tenant?.hl7Endpoint || null, requestId: payload.scanId, scanId: payload.scanId, lastError: e.message, metadata: { source: 'alertService.strokeCode' } });
        channels.push({ channel: 'hl7_adt_a02', status: 'failed', error: e.message });
      }));

      // HL7 ORM^O01 ? CTA order
      tasks.push((async () => {
        const t = await prisma.tenant.findUnique({ where: { id: payload.tenantId }, select: { hl7ConfigEncrypted: true } as any }) as any;
        const hl7Config = await decryptHl7Config(t?.hl7ConfigEncrypted);
        let capturedHl7: any = null;
        const hl7Runtime = { ...hl7Config, capture: (env: any) => { capturedHl7 = env; } };
        const id = await sendHL7ORM({ ...scan, orderType: 'CTA_HEAD_NECK', priority: 'STAT', clinicalIndication: `STROKE CODE: ${payload.primaryFinding}` }, hl7Runtime as any);
        await recordIntegrationDelivery({ tenantId: payload.tenantId, type: 'HL7_ORM', status: id ? 'success' : 'failed', target: tenant.hl7Endpoint, requestId: payload.scanId, externalId: id, scanId: payload.scanId, replayPayload: capturedHl7, lastError: id ? null : 'HL7 ORM send failed', metadata: { source: 'alertService.strokeCode' } });
        channels.push({ channel: 'hl7_orm_cta', status: id ? 'delivered' : 'failed', ...(id ? {} : { error: 'No ACK' }) as any });
      })().catch(async e => {
        await recordIntegrationDelivery({ tenantId: payload.tenantId, type: 'HL7_ORM', status: 'failed', target: tenant?.hl7Endpoint || null, requestId: payload.scanId, scanId: payload.scanId, lastError: e.message, metadata: { source: 'alertService.strokeCode' } });
        channels.push({ channel: 'hl7_orm_cta', status: 'failed', error: e.message });
      }));
    }

    // Broadcast stroke code to ALL users in tenant
    io.to(`tenant:${payload.tenantId}`).emit('stroke:code', {
      scanId: payload.scanId,
      finding: payload.primaryFinding,
      urgency: payload.urgency,
      confidence: payload.confidence,
      doorToAlertMs: payload.doorToAlertMs,
      timestamp: new Date().toISOString(),
      strokeCodeActivated: true,
    });

    await Promise.allSettled(tasks);
    logger.warn(`[STROKE CODE] ${payload.scanId}: fully activated`);
  }
}

export const alertService = new AlertService();
