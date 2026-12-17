// SEWA XAI — backend/src/services/pacsService.ts
// PACS Write-Back via DICOMweb STOW-RS (Basic Text Structured Report, Modality=SR)

import axios from 'axios';
import { v4 as uuid } from 'uuid';
import { config } from '../config/env';
import { logger } from '../utils/logger';

const BASIC_TEXT_SR_SOP_CLASS = '1.2.840.10008.5.1.4.1.1.88.11';
const EXPLICIT_VR_LITTLE_ENDIAN = '1.2.840.10008.1.2.1';
const SEWA_OID_ROOT = '2.25.';

function generateDicomUid(): string {
  // Deterministic-length numeric UID under 2.25.<uuid-int>
  const hex = uuid().replace(/-/g, '');
  const dec = BigInt(`0x${hex}`).toString(10);
  return `${SEWA_OID_ROOT}${dec}`.slice(0, 64);
}

function concatBytes(parts: Array<Buffer | Uint8Array>): Buffer {
  return Buffer.concat(parts.map((p) => new Uint8Array(p)));
}

function padEven(str: string, padChar = ' '): Buffer {
  const buf = Buffer.from(str, 'utf8');
  return buf.length % 2 === 0 ? buf : concatBytes([buf, Buffer.from(padChar, 'ascii')]);
}

function encodeElement(group: number, element: number, vr: string, value: Buffer | string): Buffer {
  const raw = typeof value === 'string'
    ? padEven(value, vr === 'UI' ? '\0' : ' ')
    : value;
  const longVRs = new Set(['OB', 'OD', 'OF', 'OL', 'OW', 'SQ', 'UC', 'UN', 'UR', 'UT']);
  const tag = Buffer.alloc(4);
  tag.writeUInt16LE(group, 0);
  tag.writeUInt16LE(element, 2);

  if (longVRs.has(vr)) {
    const hdr = Buffer.alloc(8);
    hdr.write(vr, 0, 2, 'ascii');
    hdr.writeUInt16LE(0, 2);
    hdr.writeUInt32LE(raw.length, 4);
    return concatBytes([tag, hdr, raw]);
  }
  const hdr = Buffer.alloc(4);
  hdr.write(vr, 0, 2, 'ascii');
  hdr.writeUInt16LE(raw.length, 2);
  return concatBytes([tag, hdr, raw]);
}

function encodeSequenceItem(elements: Buffer[]): Buffer {
  const body = concatBytes(elements);
  const hdr = Buffer.alloc(8);
  hdr.writeUInt16LE(0xfffe, 0);
  hdr.writeUInt16LE(0xe000, 2);
  hdr.writeUInt32LE(body.length, 4);
  return concatBytes([hdr, body]);
}

function encodeSequence(group: number, element: number, items: Buffer[]): Buffer {
  return encodeElement(group, element, 'SQ', concatBytes(items));
}

export function resolvePacsStowUrl(tenantPacsEndpoint?: string | null): string | null {
  const candidate = tenantPacsEndpoint?.trim() || config.PACS_STOW_URL?.trim();
  if (!candidate) return null;
  if (/^https?:\/\//i.test(candidate)) {
    return candidate.replace(/\/+$/, '');
  }
  return null;
}

export interface DicomSRInput {
  reportId: string;
  studyInstanceUid?: string | null;
  seriesInstanceUid?: string | null;
  patientId?: string | null;
  patientName?: string | null;
  accessionNumber?: string | null;
  impression: string;
  primaryFinding?: string | null;
  confidence?: number | null;
  signedAt?: Date;
}

/**
 * Build a minimal DICOM Part 10 Basic Text SR (1.2.840.10008.5.1.4.1.1.88.11).
 */
export function buildDicomBasicTextSR(input: DicomSRInput): { buffer: Buffer; sopInstanceUid: string } {
  const sopInstanceUid = generateDicomUid();
  const studyUid = input.studyInstanceUid || generateDicomUid();
  const seriesUid = generateDicomUid();
  const dt = input.signedAt ?? new Date();
  const dicomDate = dt.toISOString().slice(0, 10).replace(/-/g, '');
  const dicomTime = dt.toISOString().slice(11, 19).replace(/:/g, '');

  const metaElements = concatBytes([
    encodeElement(0x0002, 0x0001, 'OB', Buffer.from([0x00, 0x01])),
    encodeElement(0x0002, 0x0002, 'UI', BASIC_TEXT_SR_SOP_CLASS),
    encodeElement(0x0002, 0x0003, 'UI', sopInstanceUid),
    encodeElement(0x0002, 0x0010, 'UI', EXPLICIT_VR_LITTLE_ENDIAN),
    encodeElement(0x0002, 0x0012, 'UI', `${SEWA_OID_ROOT}1`),
  ]);

  const groupLen = Buffer.alloc(4);
  groupLen.writeUInt32LE(metaElements.length, 0);
  const metaGroup = concatBytes([
    encodeElement(0x0002, 0x0000, 'UL', groupLen),
    metaElements,
  ]);

  const findingSummary = input.primaryFinding
    ? `AI Finding: ${input.primaryFinding}${input.confidence !== undefined && input.confidence !== null ? ` (${(input.confidence * 100).toFixed(1)}%)` : ''}`
    : 'AI Finding: Not attached';

  const contentItems = [
    encodeSequenceItem([
      encodeElement(0x0040, 0xa010, 'CS', 'CONTAINS'),
      encodeElement(0x0040, 0xa040, 'CS', 'TEXT'),
      encodeElement(0x0040, 0xa160, 'UT', `${findingSummary}\n\nClinician Signed Report:\n${input.impression}`),
    ]),
  ];

  const dataset = concatBytes([
    encodeElement(0x0008, 0x0005, 'CS', 'ISO_IR 192'),
    encodeElement(0x0008, 0x0016, 'UI', BASIC_TEXT_SR_SOP_CLASS),
    encodeElement(0x0008, 0x0018, 'UI', sopInstanceUid),
    encodeElement(0x0008, 0x0020, 'DA', dicomDate),
    encodeElement(0x0008, 0x0030, 'TM', dicomTime),
    encodeElement(0x0008, 0x0050, 'SH', (input.accessionNumber || input.reportId).slice(0, 16)),
    encodeElement(0x0008, 0x0060, 'CS', 'SR'),
    encodeElement(0x0008, 0x0070, 'LO', 'SEWA XAI'),
    encodeElement(0x0010, 0x0010, 'PN', input.patientName || 'UNKNOWN'),
    encodeElement(0x0010, 0x0020, 'LO', (input.patientId || 'UNKNOWN').slice(0, 64)),
    encodeElement(0x0020, 0x000d, 'UI', studyUid),
    encodeElement(0x0020, 0x000e, 'UI', seriesUid),
    encodeElement(0x0040, 0xa491, 'CS', 'COMPLETE'),
    encodeElement(0x0040, 0xa493, 'CS', 'VERIFIED'),
    encodeSequence(0x0040, 0xa730, contentItems),
  ]);

  const preamble = Buffer.alloc(128, 0);
  const magic = Buffer.from('DICM', 'ascii');
  return {
    buffer: concatBytes([preamble, magic, metaGroup, dataset]),
    sopInstanceUid,
  };
}

/**
 * Push signed Basic Text SR to PACS via DICOMweb STOW-RS.
 * Silently no-ops (returns null) when no STOW-RS endpoint is configured.
 */
export async function sendDicomSRToPacs(report: any, scan: any): Promise<string | null> {
  const stowBase = resolvePacsStowUrl(scan?.tenant?.pacsEndpoint);
  if (!stowBase) return null;

  const patientUser = scan?.patient?.user;
  const patientName = patientUser
    ? `${patientUser.lastName || 'UNKNOWN'}^${patientUser.firstName || ''}`
    : 'UNKNOWN';

  const { buffer, sopInstanceUid } = buildDicomBasicTextSR({
    reportId: report.id,
    studyInstanceUid: scan?.dicomStudyUid,
    seriesInstanceUid: scan?.dicomSeriesUid,
    patientId: scan?.patient?.mrn || scan?.patientId,
    patientName,
    accessionNumber: scan?.id,
    impression: report.summary || report.content || '',
    primaryFinding: scan?.aiResult?.primaryFinding,
    confidence: scan?.aiResult?.confidence,
    signedAt: report.signedAt ? new Date(report.signedAt) : new Date(),
  });

  const boundary = `sewa_stow_${uuid().replace(/-/g, '')}`;
  const partHeader = Buffer.from(
    `--${boundary}\r\nContent-Type: application/dicom\r\n\r\n`,
    'ascii'
  );
  const partFooter = Buffer.from(`\r\n--${boundary}--\r\n`, 'ascii');
  const body = concatBytes([partHeader, buffer, partFooter]);

  try {
    const url = `${stowBase}/studies`;
    await axios.post(url, body, {
      headers: {
        'Content-Type': `multipart/related; type="application/dicom"; boundary=${boundary}`,
        Accept: 'application/dicom+json',
      },
      timeout: 15_000,
    });
    logger.info(`[PACS] STOW-RS Basic Text SR stored: ${sopInstanceUid} for report ${report.id}`);
    return sopInstanceUid;
  } catch (err: any) {
    logger.warn(`[PACS] STOW-RS SR write-back failed for report ${report.id}: ${err.message}`);
    return null;
  }
}
