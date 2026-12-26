import fs from 'fs';
import os from 'os';
import path from 'path';

describe('enterprise hospital integration hardening', () => {
  const oldKey = process.env.ENCRYPTION_KEY;
  const oldAllowSynthetic = process.env.ALLOW_SYNTHETIC_PACS_TEST_SEND;

  beforeAll(() => {
    process.env.ENCRYPTION_KEY = '12345678901234567890123456789012';
    delete process.env.ALLOW_SYNTHETIC_PACS_TEST_SEND;
  });
  afterAll(() => {
    if (oldKey === undefined) delete process.env.ENCRYPTION_KEY; else process.env.ENCRYPTION_KEY = oldKey;
    if (oldAllowSynthetic === undefined) delete process.env.ALLOW_SYNTHETIC_PACS_TEST_SEND; else process.env.ALLOW_SYNTHETIC_PACS_TEST_SEND = oldAllowSynthetic;
  });

  it('parses, builds and redacts Key Vault references without ciphertext', async () => {
    const kv = await import('../services/keyVaultSecretService');
    expect(kv.parseKeyVaultRef('kv:sewa-fhir-token@abc123')).toMatchObject({ name: 'sewa-fhir-token', version: 'abc123' });
    expect(kv.parseKeyVaultRef('kv://sewa-ai-prod-eu-kv/sewa-hl7-cert')).toMatchObject({ vault: 'sewa-ai-prod-eu-kv', name: 'sewa-hl7-cert', version: null });
    expect(kv.makeKeyVaultRef('sewa-fhir', { vault: 'myvault', version: 'v2' })).toBe('kv://myvault/sewa-fhir@v2');
    expect(kv.redactSecretRef('v1:iv:tag:cipher')).toBe('encrypted:v1');
    expect(() => kv.makeKeyVaultRef('../bad')).toThrow();
  });

  it('stores Key Vault references verbatim (no DB ciphertext) and builds rotation metadata', async () => {
    const s = await import('../utils/integrationSecrets');
    const ref = 'kv://sewa-ai-prod-eu-kv/fhir-token@v7';
    const stored = s.encryptFhirAuthConfig({ mode: 'bearer', token: ref } as any);
    expect(stored).toBe(ref);
    expect(s.describeStoredSecret(stored)).toMatchObject({ source: 'keyvault' });
    const summary = s.summarizeStoredAuthConfig(stored, 'fhir');
    expect(summary.source).toBe('keyvault');
    expect(summary.version).toBe('v7');
    const meta = await s.buildIntegrationSecretsMeta({ fhirAuthEncrypted: stored }, { probeKeyVault: false, rotatedFields: ['fhirAuth'] });
    expect(meta.fhirAuth?.source).toBe('keyvault');
    expect(meta.fhirAuth?.rotatedAt).toBeTruthy();
    expect(meta.fhirAuth?.lastResolvedVersion).toBe('v7');
    expect(JSON.stringify(meta)).not.toContain('v1:');
  });

  it('encrypts, size-limits and redacts persisted replay envelopes', async () => {
    const d = await import('../services/integrationDeliveryService');
    const env = { protocol: 'FHIR_R4' as const, path: '/DiagnosticReport', resource: { resourceType: 'DiagnosticReport', id: 'synthetic' } };
    const encrypted = d.encodeReplayPayload(env);
    expect(encrypted).toMatch(/^v1:/);
    expect(encrypted).not.toContain('DiagnosticReport');
    expect(d.decodeReplayPayload(encrypted)).toEqual(env);
    expect(d.redactDelivery({ id: 'x', payloadEncrypted: encrypted, metadata: { deadLetter: true } })).toMatchObject({
      id: 'x', replayable: true, replayProtocol: 'FHIR_R4', deadLetter: true,
    });
    expect(d.redactDelivery({ id: 'x', payloadEncrypted: encrypted })).not.toHaveProperty('payloadEncrypted');
    expect(d.encodeReplayPayload({ protocol: 'HL7_MLLP', message: 'A'.repeat(300 * 1024) })).toBeNull();
  });

  it('builds PACS mTLS HTTPS agent with trust bundle and refuses synthetic STOW-RS by default', async () => {
    const p = await import('../services/pacsService');
    const agent = p.buildPacsHttpsAgent({ enabled: true, cert: 'CERT', key: 'KEY', ca: 'CA', passphrase: 'PASS' });
    expect(agent).toBeDefined();
    expect((agent as any).options.rejectUnauthorized).toBe(true);
    expect((agent as any).options.cert).toBe('CERT');
    expect((agent as any).options.ca).toBe('CA');
    expect(p.buildPacsHttpsAgent({ enabled: false })).toBeUndefined();
    const disabled = await p.sendSyntheticDicomWebTestSend('https://pacs.example/dicom-web', { allowSyntheticPacsWrite: true });
    expect(disabled).toMatchObject({ ok: false, status: 'disabled' });
    expect(disabled.message.toLowerCase()).toContain('no phi');
  });

  it('normalizes and persists PACS mTLS trust bundles (canonical + legacy alias)', async () => {
    const s = await import('../utils/integrationSecrets');
    const bundle = { enabled: true, rejectUnauthorized: true, certRef: 'CERT', keyRef: 'KEY', caRef: 'CA' };
    for (const key of ['pacsMtls', 'pacsTls'] as const) {
      const encrypted = s.encryptHl7Config(s.normalizeHl7Config({ tls: true, mtls: bundle, [key]: bundle }));
      expect(encrypted).toMatch(/^v1:/);
      const resolved = await s.decryptHl7Config(encrypted);
      expect(resolved.pacsMtls).toMatchObject({ enabled: true, cert: 'CERT', key: 'KEY', ca: 'CA' });
      expect((resolved as any).pacsTls).toBeUndefined();
      const summarized = s.summarizeHl7Config(encrypted, resolved);
      expect(summarized.pacsMtls).toMatchObject({ enabled: true, hasCert: true, hasKey: true, hasCa: true });
      expect(JSON.stringify(summarized)).not.toContain('CERT');
    }
  });

  it('loads versioned per-site fixture packs and rejects invalid manifests', async () => {
    const v = await import('../services/integrationValidationService');
    expect(v.loadFixturePack('generic').source).toBe('inline');
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'sewa-fixtures-'));
    const pack = path.join(dir, 'nhs_england');
    fs.mkdirSync(pack, { recursive: true });
    fs.writeFileSync(path.join(pack, 'manifest.json'), JSON.stringify({ profile: 'nhs_england', version: 'site-2026-12-25', noPhi: true }));
    fs.writeFileSync(path.join(pack, 'fixtures.json'), JSON.stringify({
      fhirDiagnosticReport: { resourceType: 'DiagnosticReport', status: 'final', code: {} },
      fhirImagingStudy: { resourceType: 'ImagingStudy', status: 'available', subject: {} },
      hl7OruR01: 'MSH|^~\\&|SEWA|SEWA|EHR|HOSP|20261225||ORU^R01|1|P|2.5\rPID|1||SYNTH\rOBR|1||1\rOBX|1|TX|RAD||synth||||||F',
      dicomwebSrMetadata: { sopClassUid: '1.2.840.10008.5.1.4.1.1.88.33', modality: 'SR', studyInstanceUid: '1.2.3', sopInstanceUid: '1.2.4' },
    }));
    const loaded = v.loadFixturePack('nhs_england', dir);
    expect(loaded).toMatchObject({ source: 'site-pack', version: 'site-2026-12-25' });
    fs.writeFileSync(path.join(pack, 'manifest.json'), JSON.stringify({ profile: 'nhs_england', version: 'bad', noPhi: false }));
    expect(() => v.loadFixturePack('nhs_england', dir)).toThrow(/noPhi/);
    fs.rmSync(dir, { recursive: true, force: true });
  });
});
