// SEWA XAI — backend/src/services/hl7Service.ts
// Feature 9: HL7 v2 Integration — MLLP over TCP
// Exports:
//   - hl7Service singleton (used by strokeCodeService for buildADT_A02, buildORM, send)
//   - sendHL7ORM()  (used by scanController)
//   - sendHL7ORU()  (used by reportController)

import net    from 'net';
import tls    from 'tls';
import { v4 as uuid } from 'uuid';
import { config }     from '../config/env';
import { logger }     from '../utils/logger';

export type Hl7MtlsMaterial = {
  enabled?: boolean;
  rejectUnauthorized?: boolean;
  servername?: string;
  cert?: string | null;
  key?: string | null;
  ca?: string | null;
  passphrase?: string | null;
};

export type Hl7RuntimeConfig = {
  tls?: boolean;
  sendTimeoutMs?: number;
  expectAck?: boolean;
  mtls?: Hl7MtlsMaterial;
  capture?: (envelope: { protocol: 'HL7_MLLP'; message: string; endpoint: string | null }) => void;
};

// MLLP framing constants (HL7 v2 over TCP)
const MLLP_START = new Uint8Array([0x0b]);        // VT
const MLLP_END   = new Uint8Array([0x1c, 0x0d]); // FS + CR

function wrapMLLP(message: string): Uint8Array {
  const content = new TextEncoder().encode(message);
  return Buffer.concat([MLLP_START, content, MLLP_END]) as Uint8Array;
}

function formatDate(d?: Date): string {
  const dt = d ?? new Date();
  return dt.toISOString().replace(/[-:T]/g, '').slice(0, 12);
}

function msgId(): string {
  return uuid().replace(/-/g, '').slice(0, 20);
}

// ── HL7Service class — singleton used by strokeCodeService ────
class HL7Service {
  /**
   * Build ADT^A02 (Transfer Patient) message
   * Used by strokeCodeService to transfer patient to stroke unit
   */
  buildADT_A02(scan: any, destinationUnit: string): string {
    const id = msgId();
    const now = formatDate();
    return [
      `MSH|^~\\&|SEWA_AI|${config.HL7_FACILITY}|ADT|HOSPITAL|${now}||ADT^A02|${id}|P|2.5`,
      `EVN|A02|${now}`,
      `PID|1||${scan.patient?.mrn || 'UNKNOWN'}^^^SEWA^MR||${scan.patient?.user?.lastName || 'UNKNOWN'}^${scan.patient?.user?.firstName || ''}||${formatDate(scan.patient?.dateOfBirth)}|${scan.patient?.sex || 'U'}`,
      `PV1|1|E|${destinationUnit}^${destinationUnit}^${destinationUnit}|||||||NEURO|||||||`,
      `ZAI|SEWA_AI|${scan.aiResult?.primaryFinding || ''}|${scan.aiResult?.urgency || 'CRITICAL'}|STROKE_PROTOCOL`,
    ].join('\r');
  }

  /**
   * Build ORM^O01 (Order) message
   * Used by strokeCodeService to order CTA Head + Neck STAT
   */
  buildORM(scan: any, orderCode: string, priority: 'STAT' | 'URGENT' | 'ROUTINE' = 'STAT'): string {
    const id = msgId();
    const now = formatDate();
    const priorityChar = priority === 'STAT' ? 'S' : priority === 'URGENT' ? 'A' : 'R';
    return [
      `MSH|^~\\&|SEWA_AI|${config.HL7_FACILITY}|RADIS|HOSPITAL|${now}||ORM^O01|${id}|P|2.5`,
      `PID|1||${scan.patient?.mrn || 'UNKNOWN'}^^^SEWA^MR||${scan.patient?.user?.lastName || 'UNKNOWN'}^${scan.patient?.user?.firstName || ''}||${formatDate(scan.patient?.dateOfBirth)}|${scan.patient?.sex || 'U'}`,
      `PV1|1|E|ER|||||||RAD`,
      `ORC|NW|${scan.id}||${scan.hl7OrderId || ''}|SC||^^^${now}|||||RAD`,
      `OBR|1|${scan.id}||${orderCode}^${orderCode}^SEWA|||${now}|||||||||RAD|||${priorityChar}`,
    ].join('\r');
  }

  /**
   * Send a pre-built HL7 message over MLLP TCP
   * Used by strokeCodeService after building messages
   */
  async send(message: string, tenantId: string, endpoint?: string | null, runtime?: Hl7RuntimeConfig | null): Promise<string | null> {
    const id = msgId();
    const result = await sendOverMLLP(message, id, endpoint, runtime);
    if (result) logger.info(`[HL7] Message sent for tenant=${tenantId} msgId=${id}`);
    return result;
  }
}

export const hl7Service = new HL7Service();

export function resolveMllpTarget(endpoint?: string | null): { host: string; port: number } {
  if (!endpoint || !endpoint.trim()) {
    return { host: config.HL7_HOST, port: config.HL7_PORT };
  }
  const cleaned = endpoint.trim().replace(/^mllp:\/\//i, '');
  const parts = cleaned.split(':');
  const host = parts[0]?.trim() || config.HL7_HOST;
  const parsedPort = parts[1] ? Number.parseInt(parts[1], 10) : config.HL7_PORT;
  const port = Number.isFinite(parsedPort) && parsedPort > 0 ? parsedPort : config.HL7_PORT;
  return { host, port };
}

// ── Standalone functions — used by scanController & reportController ──

/** Extract MSH-10 message control ID from a raw HL7 message (used for replay externalId). */
export function extractHl7MessageId(message: string): string | null {
  const msh = message.split(/\r|\n/).find((l) => l.startsWith('MSH|'));
  return msh?.split('|')[9] || null;
}

/** Send a pre-built raw HL7 message over MLLP (used for exact persisted payload replay). */
export async function sendHL7RawMessage(message: string, endpoint?: string | null, runtime?: Hl7RuntimeConfig | null): Promise<string | null> {
  const id = extractHl7MessageId(message) || msgId();
  return sendOverMLLP(message, id, endpoint, runtime);
}

export function buildHL7ORMMessage(scan: any): string {
  const id = msgId();
  const now = formatDate();
  return [
    `MSH|^~\\&|SEWA_AI|${config.HL7_FACILITY}|PACS|HOSPITAL|${now}||ORM^O01|${id}|P|2.5`,
    `PID|1||${scan.patient?.mrn || 'UNKNOWN'}^^^SEWA^MR||${scan.patient?.user?.lastName || 'UNKNOWN'}^${scan.patient?.user?.firstName || ''}||${formatDate(scan.patient?.dateOfBirth)}|${scan.patient?.sex || 'U'}`,
    `PV1|1|O|RAD|||||||RAD`,
    `ORC|NW|${scan.id}||${scan.hl7OrderId || ''}|SC||^^^${now}|||||RAD`,
    `OBR|1|${scan.id}||${scan.modality}^${scan.bodyPart}^SEWA|||${now}|||||||||RAD|||${scan.priority === 'STAT' ? 'S' : scan.priority === 'URGENT' ? 'A' : 'R'}`,
  ].join('\r');
}

/** ORM^O01 — called on scan upload */
export async function sendHL7ORM(scan: any, runtime?: Hl7RuntimeConfig | null): Promise<string | null> {
  const msg = buildHL7ORMMessage(scan);
  return sendRawOrBuiltHL7(msg, scan.endpoint || scan.tenant?.hl7Endpoint, runtime);
}

export function buildHL7ORUMessage(data: any): string {
  const id = msgId();
  const now = formatDate();
  const scanId = data.scanId || data.id;
  const finding = data.finding || data.aiResult?.primaryFinding || '';
  const confidence = data.confidence !== undefined ? data.confidence : (data.aiResult?.confidence || 0);
  const impression = data.impression || '';
  return [
    `MSH|^~\\&|SEWA_AI|${config.HL7_FACILITY}|EHR|HOSPITAL|${now}||ORU^R01|${id}|P|2.5`,
    `PID|1||${data.patient?.mrn || 'UNKNOWN'}^^^SEWA^MR||${data.patient?.user?.lastName || ''}^${data.patient?.user?.firstName || ''}`,
    `OBR|1|${scanId}||${data.modality || 'CT'}^${data.bodyPart || 'HEAD'}^SEWA|||${formatDate(data.receivedAt)}|||||||||||F`,
    `OBX|1|TX|RAD_REPORT^Radiology Report^SEWA||${impression.replace(/\r?\n/g, ' ')}||||||F`,
    `OBX|2|TX|AI_FINDING^AI Primary Finding^SEWA||${finding}||||||F`,
    `OBX|3|NM|AI_CONFIDENCE^AI Confidence^SEWA||${(confidence * 100).toFixed(1)}|%|||||F`,
  ].join('\r');
}

/** ORU^R01 — called after report is signed OR on AI triage alert */
export async function sendHL7ORU(data: any, runtime?: Hl7RuntimeConfig | null): Promise<string | null> {
  const msg = buildHL7ORUMessage(data);
  return sendRawOrBuiltHL7(msg, data.endpoint || data.tenant?.hl7Endpoint, runtime);
}

export function buildHL7ADTMessage(data: any): string {
  const id = msgId();
  const now = formatDate();
  return [
    `MSH|^~\\&|SEWA_AI|${config.HL7_FACILITY}|ADT|HOSPITAL|${now}||ADT^A02|${id}|P|2.5`,
    `EVN|A02|${now}`,
    `PID|1||${data.patient?.mrn || 'UNKNOWN'}^^^SEWA^MR||${data.patient?.user?.lastName || 'UNKNOWN'}^${data.patient?.user?.firstName || ''}||${formatDate(data.patient?.dateOfBirth)}|${data.patient?.sex || 'U'}`,
    `PV1|1|E|${data.destinationUnit || 'STROKE_UNIT'}^^^||||||||||||||`,
  ].join('\r');
}

/** ADT^A02 — called during stroke code activation */
export async function sendHL7ADT(data: any, runtime?: Hl7RuntimeConfig | null): Promise<string | null> {
  const msg = buildHL7ADTMessage(data);
  return sendRawOrBuiltHL7(msg, data.endpoint || data.tenant?.hl7Endpoint, runtime);
}

async function sendRawOrBuiltHL7(msg: string, endpoint?: string | null, runtime?: Hl7RuntimeConfig | null) {
  const resolvedEndpoint = endpoint || null;
  try { runtime?.capture?.({ protocol: 'HL7_MLLP', message: msg, endpoint: resolvedEndpoint }); } catch { /* ignore */ }
  return sendOverMLLP(msg, extractHl7MessageId(msg) || msgId(), resolvedEndpoint, runtime);
}

// ── Internal TCP/MLLP transport ───────────────────────────────
async function sendOverMLLP(message: string, id: string, endpoint?: string | null, runtime?: Hl7RuntimeConfig | null): Promise<string | null> {
  const target = resolveMllpTarget(endpoint);
  const timeoutMs = Math.min(30000, Math.max(1000, runtime?.sendTimeoutMs ?? 10_000));
  const expectAck = runtime?.expectAck !== false;
  return new Promise((resolve) => {
    const mtls = runtime?.mtls;
    const useTls = Boolean(runtime?.tls || mtls?.enabled);
    const tlsOptions: tls.ConnectionOptions = {
      host: target.host,
      port: target.port,
      servername: mtls?.servername || target.host,
      rejectUnauthorized: mtls?.rejectUnauthorized !== false,
    };
    if (mtls?.cert) tlsOptions.cert = mtls.cert;
    if (mtls?.key) tlsOptions.key = mtls.key;
    if (mtls?.ca) tlsOptions.ca = mtls.ca;
    if (mtls?.passphrase) tlsOptions.passphrase = mtls.passphrase;

    const socket: net.Socket = useTls
      ? (tls.connect(tlsOptions) as unknown as net.Socket)
      : net.connect({ host: target.host, port: target.port });

    let settled = false;
    const finish = (v: string | null) => { if (settled) return; settled = true; try { socket.destroy(); } catch { /* ignore */ } resolve(v); };
    socket.setTimeout(timeoutMs);

    socket.on(useTls ? 'secureConnect' : 'connect', () => {
      socket.write(wrapMLLP(message));
      if (!expectAck) {
        logger.info(`[HL7] Sent ${id} (ACK not required)`);
        finish(id);
      }
    });

    socket.on('data', (data: Buffer) => {
      const ack = data.toString('utf8').replace(/[\x0b\x1c\x0d]/g, '');
      if (ack.includes('AA') || ack.includes('CA')) {
        logger.info(`[HL7] ACK received for ${id}`);
        finish(id);
      } else {
        logger.warn(`[HL7] NACK for ${id}: ${ack.slice(0, 120)}`);
        finish(null);
      }
    });

    socket.on('error', (err) => {
      logger.warn(`[HL7] ${useTls ? 'TLS' : 'TCP'} error: ${err.message}`);
      finish(null);
    });

    socket.on('timeout', () => {
      logger.warn(`[HL7] timeout for ${id}`);
      finish(null);
    });
  });
}

// ── Health check ─────────────────────────────────────────────────────────
export async function checkHL7Health(endpoint?: string | null, runtime?: Hl7RuntimeConfig | null): Promise<{ enabled: boolean; reachable: boolean; host: string; port: number; configured: boolean; tls?: boolean }> {
  const configured = Boolean((endpoint || config.HL7_HOST || '').trim());
  const target = resolveMllpTarget(endpoint);
  const host = target.host;
  const port = target.port;
  const mtls = runtime?.mtls;
  const useTls = Boolean(runtime?.tls || mtls?.enabled);

  return new Promise((resolve) => {
    const done = (reachable: boolean) => {
      resolve({ enabled: configured, reachable, host, port, configured, tls: useTls });
    };
    const socket: net.Socket = useTls
      ? (tls.connect({
          host,
          port,
          servername: mtls?.servername || host,
          rejectUnauthorized: mtls?.rejectUnauthorized !== false,
          ...(mtls?.cert ? { cert: mtls.cert } : {}),
          ...(mtls?.key ? { key: mtls.key } : {}),
          ...(mtls?.ca ? { ca: mtls.ca } : {}),
          ...(mtls?.passphrase ? { passphrase: mtls.passphrase } : {}),
        }) as unknown as net.Socket)
      : new net.Socket();
    socket.setTimeout(2000);

    socket.on(useTls ? 'secureConnect' : 'connect', () => {
      socket.destroy();
      done(true);
    });

    socket.on('error', () => {
      try { socket.destroy(); } catch { /* ignore */ }
      done(false);
    });

    socket.on('timeout', () => {
      socket.destroy();
      done(false);
    });
  });
}
