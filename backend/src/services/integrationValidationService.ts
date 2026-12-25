// SEWA XAI - backend/src/services/integrationValidationService.ts
// Mapping/conformance validation harness for tenant integrations.
// Uses synthetic fixtures only (no PHI). Supports profile-based schema checks.

import net from 'net';
import fs from 'fs';
import path from 'path';
import { checkFHIRHealth } from './fhirService';
import { checkHL7Health } from './hl7Service';
import type { FhirAuthConfig } from './fhirService';

export type ValidationProfile = 'generic' | 'nhs_england' | 'epic' | 'meditech' | 'oracle_cerner';

type Check = {
  target: 'fhir' | 'hl7' | 'pacs';
  profile: string;
  ok: boolean;
  status: string;
  message: string;
  endpoint?: string | null;
  schemaOk?: boolean;
  details?: Record<string, unknown>;
};

const PROFILES: ValidationProfile[] = ['generic', 'nhs_england', 'epic', 'meditech', 'oracle_cerner'];

export type FixturePack = {
  source: 'inline' | 'site-pack';
  version: string;
  profile: ValidationProfile;
  fixtures: { fhirDiagnosticReport: unknown; fhirImagingStudy: unknown; hl7OruR01: string; dicomwebSrMetadata: unknown };
  path?: string;
};

/** Load a versioned per-site/profile fixture pack from INTEGRATION_FIXTURE_DIR (or explicit dir). Fallback: inline synthetic defaults. */
export function loadFixturePack(profile: ValidationProfile, fixtureDir?: string | null): FixturePack {
  const dir = fixtureDir || process.env.INTEGRATION_FIXTURE_DIR;
  if (dir && PROFILES.includes(profile)) {
    try {
      const profileDir = path.join(dir, profile);
      const manifestPath = path.join(profileDir, 'manifest.json');
      const fixturePath = path.join(profileDir, 'fixtures.json');
      if (fs.existsSync(manifestPath) && fs.existsSync(fixturePath)) {
        const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
        const fixtures = JSON.parse(fs.readFileSync(fixturePath, 'utf8'));
        if (manifest.profile !== profile || !manifest.version || manifest.noPhi !== true) {
          throw new Error('Fixture pack manifest must declare matching profile, version, and noPhi: true');
        }
        if (typeof fixtures.hl7OruR01 !== 'string' || !fixtures.fhirDiagnosticReport || !fixtures.fhirImagingStudy || !fixtures.dicomwebSrMetadata) {
          throw new Error('Fixture pack fixtures.json must contain hl7OruR01 (string), fhirDiagnosticReport, fhirImagingStudy and dicomwebSrMetadata');
        }
        return { source: 'site-pack', version: String(manifest.version), profile, fixtures, path: profileDir };
      }
    } catch (err: any) {
      throw new Error(`Invalid fixture pack for ${profile}: ${err.message}`);
    }
  }
  return {
    source: 'inline',
    version: 'inline-v1',
    profile,
    fixtures: {
      fhirDiagnosticReport: fhirDiagnosticReportFixture(profile),
      fhirImagingStudy: fhirImagingStudyFixture(profile),
      hl7OruR01: hl7OruFixture(profile),
      dicomwebSrMetadata: pacsSrFixture(profile),
    },
  };
}

export function listValidationProfiles() {
  const dir = process.env.INTEGRATION_FIXTURE_DIR;
  return PROFILES.map((id) => {
    let packVersion = 'inline-v1';
    if (dir) {
      try {
        const m = JSON.parse(fs.readFileSync(path.join(dir, id, 'manifest.json'), 'utf8'));
        if (m.version) packVersion = `site:${m.version}`;
      } catch { /* no pack for this profile */ }
    }
    return {
      id,
      label: id === 'nhs_england' ? 'NHS England (FHIR/HL7/DICOMweb)' : id.charAt(0).toUpperCase() + id.slice(1),
      fixturePackVersion: packVersion,
    };
  });
}

function fhirDiagnosticReportFixture(profile: ValidationProfile) {
  return {
    resourceType: 'DiagnosticReport',
    status: 'final',
    category: [{ coding: [{ system: 'http://terminology.hl7.org/CodeSystem/v2-0074', code: 'RAD' }] }],
    code: { coding: [{ system: 'http://loinc.org', code: '24627-2', display: 'CT Chest' }], text: 'CT Head' },
    subject: { reference: 'Patient/example' },
    effectiveDateTime: '2026-01-01T00:00:00Z',
    conclusion: 'No acute intracranial hemorrhage identified (synthetic validation fixture).',
    meta: { profile: profile === 'nhs_england' ? ['https://fhir.nhs.uk/StructureDefinition/NHSDigital-DiagnosticReport'] : undefined },
  };
}

function fhirImagingStudyFixture(_profile: ValidationProfile) {
  return {
    resourceType: 'ImagingStudy',
    status: 'available',
    subject: { reference: 'Patient/example' },
    started: '2026-01-01T00:00:00Z',
    modality: [{ system: 'http://dicom.nema.org/resources/ontology/DCM', code: 'CT' }],
    description: 'Synthetic validation fixture',
  };
}

function hl7OruFixture(profile: ValidationProfile) {
  const sendingApp = profile === 'meditech' ? 'MEDITECH' : profile === 'epic' ? 'EPIC' : 'SEWA';
  return [
    `MSH|^~\\&|${sendingApp}|RAD|HIS|HOSP|20260101010101||ORU^R01|VAL0001|P|2.5.1`,
    'PID|||PAT001^^^HOSP^MR||DOE^JANE',
    'OBR|1||ORD001|CTH^CT Head^LOCAL',
    'OBX|1|TX|FINDING^Findings||No acute intracranial hemorrhage identified (synthetic validation fixture)||||||F',
  ].join('\r');
}

function pacsSrFixture(_profile: ValidationProfile) {
  return {
    sopClassUid: '1.2.840.10008.5.1.4.1.1.88.11', // Basic Text SR
    modality: 'SR',
    patientId: 'PAT001',
    studyInstanceUid: '1.2.826.0.1.3680043.10.1.1.100.1',
    seriesInstanceUid: '1.2.826.0.1.3680043.10.1.1.100.2',
    sopInstanceUid: '1.2.826.0.1.3680043.10.1.1.100.3',
  };
}

function validateFhirFixture(f: any): { ok: boolean; errors: string[] } {
  const errors: string[] = [];
  if (f.resourceType !== 'DiagnosticReport' && f.resourceType !== 'ImagingStudy') errors.push('resourceType must be DiagnosticReport or ImagingStudy');
  if (!f.status) errors.push('status is required');
  if (f.resourceType === 'DiagnosticReport') {
    if (!f.code?.text && !f.code?.coding?.length) errors.push('DiagnosticReport.code is required');
    if (!f.subject?.reference) errors.push('DiagnosticReport.subject.reference is required');
  }
  if (f.resourceType === 'ImagingStudy') {
    if (!f.subject?.reference) errors.push('ImagingStudy.subject.reference is required');
  }
  return { ok: errors.length === 0, errors };
}

function validateHl7Fixture(msg: string): { ok: boolean; errors: string[] } {
  const errors: string[] = [];
  const lines = msg.split(/\r|\n/).filter(Boolean);
  const has = (seg: string) => lines.some((l) => l.startsWith(seg + '|'));
  if (!has('MSH')) errors.push('MSH segment missing');
  if (!has('PID')) errors.push('PID segment missing');
  if (!has('OBR')) errors.push('OBR segment missing');
  if (!has('OBX')) errors.push('OBX segment missing');
  const msh = lines.find((l) => l.startsWith('MSH|')) || '';
  if (msh && !msh.includes('ORU^R01')) errors.push('MSH message type should contain ORU^R01');
  return { ok: errors.length === 0, errors };
}

function validatePacsFixture(f: any): { ok: boolean; errors: string[] } {
  const errors: string[] = [];
  if (!f.sopClassUid) errors.push('sopClassUid is required');
  if (f.modality !== 'SR') errors.push('modality must be SR for SR write-back validation');
  if (!f.studyInstanceUid || !f.sopInstanceUid) errors.push('studyInstanceUid and sopInstanceUid are required');
  return { ok: errors.length === 0, errors };
}

async function tcpReachable(endpoint: string): Promise<boolean> {
  const [host, portStr] = endpoint.split(':');
  const port = Number(portStr || process.env.PACS_PORT || 11112);
  if (!host || !port) return false;
  return await new Promise<boolean>((resolve) => {
    const socket = new net.Socket();
    socket.setTimeout(3000);
    socket.connect(port, host, () => { socket.destroy(); resolve(true); });
    socket.on('error', () => { socket.destroy(); resolve(false); });
    socket.on('timeout', () => { socket.destroy(); resolve(false); });
  });
}

export async function runIntegrationValidation(input: {
  profile: ValidationProfile;
  target: 'all' | 'fhir' | 'hl7' | 'pacs';
  tenant: { fhirBaseUrl?: string | null; hl7Endpoint?: string | null; pacsEndpoint?: string | null };
  fhirAuth?: FhirAuthConfig | null;
  pacsAuthMode?: string;
  hl7Tls?: boolean;
  hl7ExpectAck?: boolean;
  hl7Mtls?: any;
  fixtureDir?: string | null;
}): Promise<{ ok: boolean; checks: Check[]; fixtures: Record<string, unknown>; fixturePack: { source: string; version: string; profile: string } }> {
  const { profile, target, tenant } = input;
  const checks: Check[] = [];

  const pack = loadFixturePack(profile, input.fixtureDir);
  const fhirFixture = pack.fixtures.fhirDiagnosticReport;
  const imagingFixture = pack.fixtures.fhirImagingStudy;
  const hl7Fixture = pack.fixtures.hl7OruR01;
  const pacsFixture = pack.fixtures.dicomwebSrMetadata;
  const fixturePack = { source: pack.source, version: pack.version, profile: pack.profile };

  if (target === 'all' || target === 'fhir') {
    const baseUrl = tenant.fhirBaseUrl || null;
    const schema = validateFhirFixture(fhirFixture);
    const imagingSchema = validateFhirFixture(imagingFixture);
    if (!baseUrl) {
      checks.push({ target: 'fhir', profile, ok: false, status: 'not_configured', schemaOk: schema.ok && imagingSchema.ok, endpoint: null, message: 'FHIR base URL not configured', details: { schemaErrors: [...schema.errors, ...imagingSchema.errors] } });
    } else {
      const health = await checkFHIRHealth({ baseUrl, auth: input.fhirAuth || null } as any);
      const authNote = health.httpStatus === 401 || health.httpStatus === 403 ? ` (auth HTTP ${health.httpStatus})` : '';
      checks.push({
        target: 'fhir', profile, endpoint: baseUrl,
        ok: Boolean(health.reachable) && schema.ok && imagingSchema.ok,
        status: health.reachable ? 'reachable' : 'unreachable',
        schemaOk: schema.ok && imagingSchema.ok,
        message: health.reachable ? `FHIR reachable and fixtures pass schema checks (no PHI sent)${authNote}` : 'FHIR endpoint unreachable',
        details: { authMode: (input.fhirAuth as any)?.mode || 'env/default', authOk: health.authOk, httpStatus: health.httpStatus, schemaErrors: [...schema.errors, ...imagingSchema.errors] },
      });
    }
  }

  if (target === 'all' || target === 'hl7') {
    const schema = validateHl7Fixture(hl7Fixture);
    if (!tenant.hl7Endpoint) {
      checks.push({ target: 'hl7', profile, ok: false, status: 'not_configured', schemaOk: schema.ok, endpoint: null, message: 'HL7 endpoint not configured', details: { schemaErrors: schema.errors } });
    } else {
      const h = await checkHL7Health(tenant.hl7Endpoint, { tls: input.hl7Tls, mtls: input.hl7Mtls });
      checks.push({
        target: 'hl7', profile, endpoint: tenant.hl7Endpoint,
        ok: Boolean(h.reachable) && schema.ok,
        status: h.reachable ? 'reachable' : 'unreachable',
        schemaOk: schema.ok,
        message: h.reachable ? 'HL7 MLLP reachable and ORU^R01 fixture passes schema checks' : 'HL7 endpoint unreachable',
        details: { tls: Boolean(h.tls || input.hl7Tls), mtls: Boolean(input.hl7Mtls?.cert && input.hl7Mtls?.key), expectAck: input.hl7ExpectAck !== false, schemaErrors: schema.errors },
      });
    }
  }

  if (target === 'all' || target === 'pacs') {
    const schema = validatePacsFixture(pacsFixture);
    const endpoint = tenant.pacsEndpoint || null;
    if (!endpoint) {
      checks.push({ target: 'pacs', profile, ok: false, status: 'not_configured', schemaOk: schema.ok, endpoint: null, message: 'PACS endpoint not configured', details: { schemaErrors: schema.errors } });
    } else if (endpoint.startsWith('http://') || endpoint.startsWith('https://')) {
      checks.push({
        target: 'pacs', profile, endpoint,
        ok: schema.ok,
        status: 'configured',
        schemaOk: schema.ok,
        message: 'DICOMweb endpoint configured and SR fixture passes schema checks. Run a real signed-report write-back for end-to-end STOW-RS confirmation.',
        details: { mode: 'DICOMweb STOW-RS', authMode: input.pacsAuthMode || 'none', schemaErrors: schema.errors, testSend: 'Use signed report write-back (real send) after configuration' },
      });
    } else {
      const reachable = await tcpReachable(endpoint);
      checks.push({
        target: 'pacs', profile, endpoint,
        ok: reachable && schema.ok,
        status: reachable ? 'reachable' : 'unreachable',
        schemaOk: schema.ok,
        message: reachable ? 'PACS TCP reachable; SR fixture passes schema checks. Configure DICOMweb STOW-RS URL for SR write-back.' : 'PACS endpoint unreachable',
        details: { mode: 'DICOM TCP', schemaErrors: schema.errors },
      });
    }
  }

  const ok = checks.length > 0 && checks.every((c) => c.ok || c.status === 'configured');
  return { ok, checks, fixturePack, fixtures: { fhirDiagnosticReport: fhirFixture, fhirImagingStudy: imagingFixture, hl7OruR01: hl7Fixture, dicomwebSrMetadata: pacsFixture } };
}
