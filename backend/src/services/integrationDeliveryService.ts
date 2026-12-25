import crypto from 'crypto';
import { prisma } from '../utils/prismaClient';
import { logger } from '../utils/logger';
import { encryptJson, decryptJson } from '../utils/crypto';

export type DeliveryType = 'FHIR_DIAGNOSTIC_REPORT' | 'FHIR_IMAGING_STUDY' | 'HL7_ORU' | 'HL7_ORM' | 'HL7_ADT' | 'PACS_STOW_SR';
export type DeliveryStatus = 'pending' | 'success' | 'failed' | 'retrying';

export type ReplayEnvelope =
  | { protocol: 'FHIR_R4'; path: string; resource: unknown; baseUrl?: string | null }
  | { protocol: 'HL7_MLLP'; message: string; endpoint?: string | null }
  | { protocol: 'DICOM_STOW_RS'; reportId?: string | null; scanId?: string | null; endpoint?: string | null };

const MAX_REPLAY_BYTES = 256 * 1024;

export function hashPayload(payload: unknown): string {
  return crypto.createHash('sha256').update(JSON.stringify(payload ?? null)).digest('hex');
}

export function nextRetryAt(attempt: number): Date {
  const delayMs = Math.min(30 * 60 * 1000, 60 * 1000 * Math.max(1, attempt)); // 1m,2m,3m... capped 30m
  return new Date(Date.now() + delayMs);
}

export const DELIVERY_MAX_ATTEMPTS = Number(process.env.INTEGRATION_DELIVERY_MAX_ATTEMPTS || 5);

/** Encrypt a size-limited replay envelope at rest. Never log plaintext. */
export function encodeReplayPayload(envelope: ReplayEnvelope): string | null {
  try {
    const serialized = JSON.stringify({ kind: 'replay', envelope });
    if (Buffer.byteLength(serialized, 'utf8') > MAX_REPLAY_BYTES) {
      logger.warn('[IntegrationDelivery] replay envelope exceeds size limit; not persisted');
      return null;
    }
    return encryptJson({ kind: 'replay', envelope });
  } catch {
    return null;
  }
}

/** Decrypt a persisted replay envelope; returns null when absent or malformed. */
export function decodeReplayPayload(payloadEncrypted: string | null | undefined): ReplayEnvelope | null {
  if (!payloadEncrypted) return null;
  try {
    const parsed = decryptJson<any>(payloadEncrypted);
    if (parsed?.kind === 'replay' && parsed?.envelope?.protocol) return parsed.envelope as ReplayEnvelope;
    return null;
  } catch {
    return null;
  }
}

export async function recordIntegrationDelivery(input: {
  tenantId: string;
  type: DeliveryType;
  status: DeliveryStatus;
  target?: string | null;
  payload?: unknown;
  replayPayload?: ReplayEnvelope | null;
  requestId?: string | null;
  externalId?: string | null;
  attempts?: number;
  lastError?: string | null;
  scanId?: string | null;
  reportId?: string | null;
  metadata?: Record<string, unknown> | null;
}) {
  try {
    const attempts = input.attempts ?? 1;
    const hashSource = input.replayPayload ?? input.payload;
    const payloadHash = hashSource === undefined ? null : hashPayload({ type: input.type, target: input.target ?? null, payload: hashSource });
    const payloadEncrypted = input.replayPayload ? encodeReplayPayload(input.replayPayload) : null;
    // Idempotency: if same tenant/type/request/payload already succeeded, do not create duplicate success.
    if (input.status === 'success' && input.requestId && payloadHash) {
      const existing = await (prisma as any).integrationDelivery.findFirst({ where: { tenantId: input.tenantId, type: input.type, requestId: input.requestId, payloadHash, status: 'success' } });
      if (existing) return existing;
    }
    const failed = input.status === 'failed' || input.status === 'retrying';
    const finalFail = failed && attempts >= DELIVERY_MAX_ATTEMPTS;
    const metadata = {
      ...((input.metadata as any) || {}),
      ...(finalFail ? { deadLetter: true, manualReview: true } : {}),
      ...(payloadEncrypted ? { replayable: true, replayProtocol: input.replayPayload?.protocol } : {}),
    };
    return await (prisma as any).integrationDelivery.create({
      data: {
        tenantId: input.tenantId,
        type: input.type,
        status: input.status === 'success' ? 'success' : (finalFail ? 'failed' : 'retrying'),
        target: input.target ?? null,
        payloadHash,
        payloadEncrypted,
        requestId: input.requestId ?? null,
        externalId: input.externalId ?? null,
        attempts,
        lastError: input.lastError ?? null,
        lastAttemptAt: new Date(),
        nextRetryAt: (input.status === 'success' || finalFail) ? null : (failed ? nextRetryAt(attempts) : null),
        scanId: input.scanId ?? null,
        reportId: input.reportId ?? null,
        metadata: metadata as any,
      },
    });
  } catch (err: any) {
    logger.warn(`[IntegrationDelivery] record failed: ${err.message}`);
    return null;
  }
}

export async function markDeliverySuccess(id: string, externalId?: string | null, metadata?: Record<string, unknown>) {
  return (prisma as any).integrationDelivery.update({
    where: { id },
    data: { status: 'success', externalId: externalId ?? undefined, lastError: null, lastAttemptAt: new Date(), nextRetryAt: null, metadata: metadata as any },
  }).catch(() => null);
}

export async function markDeliveryFailure(id: string, error: string, attempt: number, metadata?: Record<string, unknown>) {
  const maxAttempts = Number(process.env.INTEGRATION_DELIVERY_MAX_ATTEMPTS || 5);
  const final = attempt >= maxAttempts;
  return (prisma as any).integrationDelivery.update({
    where: { id },
    data: {
      status: final ? 'failed' : 'retrying',
      lastError: String(error).slice(0, 4000),
      attempts: attempt,
      lastAttemptAt: new Date(),
      nextRetryAt: final ? null : nextRetryAt(attempt),
      metadata: { ...((metadata as any) || {}), ...(final ? { deadLetter: true, manualReview: true } : {}) } as any,
    },
  }).catch(() => null);
}

/** Strip encrypted replay bodies before any API response. */
export function redactDelivery(row: any) {
  if (!row) return null;
  const { payloadEncrypted, ...safe } = row;
  const envelope = decodeReplayPayload(payloadEncrypted);
  return {
    ...safe,
    replayable: Boolean(payloadEncrypted),
    replayProtocol: (safe.metadata as any)?.replayProtocol || envelope?.protocol || null,
    deadLetter: Boolean((safe.metadata as any)?.deadLetter),
    manualReview: Boolean((safe.metadata as any)?.manualReview),
  };
}

export async function listIntegrationDeliveries(tenantId: string, limit = 50, filters?: { type?: string; status?: string; deadLetter?: boolean }) {
  const where: any = { tenantId };
  if (filters?.type) where.type = filters.type;
  if (filters?.status) where.status = filters.status;
  if (filters?.deadLetter) where.metadata = { path: ['deadLetter'], equals: true };
  const rows = await (prisma as any).integrationDelivery.findMany({
    where,
    orderBy: { createdAt: 'desc' },
    take: Math.min(200, Math.max(1, limit)),
  });
  return rows.map(redactDelivery);
}

export async function getIntegrationDelivery(tenantId: string, id: string) {
  const row = await (prisma as any).integrationDelivery.findFirst({ where: { id, tenantId } });
  return redactDelivery(row);
}

export async function enqueueDeliveryRetry(tenantId: string, id: string) {
  const row = await (prisma as any).integrationDelivery.findFirst({ where: { id, tenantId } });
  if (!row) return null;
  const updated = await (prisma as any).integrationDelivery.update({
    where: { id },
    data: { status: 'retrying', nextRetryAt: new Date(), lastError: row.lastError || null, metadata: { ...((row.metadata as any) || {}), deadLetter: false, manualReview: false, reQueued: true } as any },
  });
  return redactDelivery(updated);
}

export async function resolveDeliveryPayload(tenantId: string, id: string): Promise<ReplayEnvelope | null> {
  const row = await (prisma as any).integrationDelivery.findFirst({ where: { id, tenantId }, select: { payloadEncrypted: true } });
  return decodeReplayPayload(row?.payloadEncrypted);
}
