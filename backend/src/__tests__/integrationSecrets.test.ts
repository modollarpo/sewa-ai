describe('integrationSecrets', () => {
  const old = process.env.ENCRYPTION_KEY;
  beforeAll(() => { process.env.ENCRYPTION_KEY = '12345678901234567890123456789012'; });

  it('encrypts and decrypts fhir bearer config', async () => {
    process.env.ENCRYPTION_KEY = '12345678901234567890123456789012';
    const { decryptFhirAuthConfig, encryptFhirAuthConfig } = await import('../utils/integrationSecrets');
    const enc = encryptFhirAuthConfig({ mode: 'bearer', token: 'secret-token' } as any);
    expect(enc).toBeTruthy();
    expect(enc).not.toContain('secret-token');
    const dec = await decryptFhirAuthConfig(enc);
    expect(dec.mode).toBe('bearer');
    expect((dec as any).token).toBe('secret-token');
  });

  it('summarizes secrets for API responses', async () => {
    const { summarizeFhirAuth } = await import('../utils/integrationSecrets');
    const redacted = summarizeFhirAuth({ mode: 'client_credentials', tokenUrl: 'https://idp/token', clientId: 'cid', clientSecret: 'supersecret', scope: 'system/*.write' } as any);
    expect(redacted.mode).toBe('client_credentials');
    expect((redacted as any).clientSecret).not.toBe('supersecret');
    expect(String((redacted as any).clientSecret)).toMatch(/\*+|\.{3}/);
    expect((redacted as any).clientId).toBe('cid');
  });

  afterAll(() => { if (old === undefined) delete process.env.ENCRYPTION_KEY; else process.env.ENCRYPTION_KEY = old; });
});
