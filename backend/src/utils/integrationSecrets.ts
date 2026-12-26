import { encryptJson, decryptJson, maskSecret } from './crypto';
import { isEncryptedPayload, isKeyVaultRef, makeKeyVaultRef, parseKeyVaultRef, redactSecretRef, resolveKeyVaultSecret, type SecretRefMeta } from '../services/keyVaultSecretService';

export type FhirAuthConfig =
  | { mode: 'none' }
  | { mode: 'bearer'; token: string }
  | { mode: 'client_credentials'; tokenUrl: string; clientId: string; clientSecret: string; scope?: string };

export type PacsAuthConfig =
  | { mode: 'none' }
  | { mode: 'bearer'; token: string }
  | { mode: 'basic'; username: string; password: string };

export type CertRef = {
  certRef?: string | null;      // kv ref or encrypted PEM payload
  keyRef?: string | null;       // kv ref or encrypted PEM payload
  caRef?: string | null;        // kv ref or encrypted PEM payload
  passphraseRef?: string | null;// kv ref or encrypted string payload
};

export type Hl7Config = {
  tls?: boolean;
  sendTimeoutMs?: number;
  expectAck?: boolean;
  note?: string;
  mtls?: CertRef & { enabled?: boolean; rejectUnauthorized?: boolean; servername?: string; cert?: string | null; key?: string | null; ca?: string | null; passphrase?: string };
  pacsMtls?: CertRef & { enabled?: boolean; rejectUnauthorized?: boolean; cert?: string | null; key?: string | null; ca?: string | null; passphrase?: string };
};

export type PacsTlsConfig = CertRef & { enabled?: boolean; rejectUnauthorized?: boolean };

export type SecretSource = 'none' | 'encrypted' | 'keyvault';

export type SecretMeta = {
  source: SecretSource;
  ref?: SecretRefMeta | null;
  configuredAt?: string;
  rotatedAt?: string;
  lastResolvedAt?: string | null;
  lastResolvedVersion?: string | null;
  expiresOn?: string | null;
  lastError?: string | null;
};

export type IntegrationSecretsMeta = {
  updatedAt: string;
  fhirAuth?: SecretMeta;
  pacsAuth?: SecretMeta;
  hl7Mtls?: { cert?: SecretMeta; key?: SecretMeta; ca?: SecretMeta; passphrase?: SecretMeta };
  pacsMtls?: { cert?: SecretMeta; key?: SecretMeta; ca?: SecretMeta; passphrase?: SecretMeta };
};

const MAX_SECRET_BYTES = 64 * 1024;

function assertSecretSize(value: string, label: string) {
  const bytes = Buffer.byteLength(value, 'utf8');
  if (bytes > MAX_SECRET_BYTES) throw new Error(`${label} is too large (${bytes} bytes). Use a Key Vault reference for large cert material.`);
}

function maybeKeyVaultRef(input: any): string | null {
  if (!input) return null;
  if (typeof input === 'string' && isKeyVaultRef(input.trim())) {
    parseKeyVaultRef(input.trim());
    return input.trim();
  }
  if (typeof input === 'object' && (input.secretRef || input.keyVaultRef || input.kv)) {
    const ref = String(input.secretRef || input.keyVaultRef || input.kv).trim();
    parseKeyVaultRef(ref);
    return ref;
  }
  return null;
}

function encodeSecretInput(value: string, label: string): string {
  const ref = maybeKeyVaultRef(value);
  if (ref) return ref;
  assertSecretSize(value, label);
  return encryptJson({ kind: 'secret', value });
}

function encodeCertInput(input: any, label: string): string | null {
  if (input === undefined || input === null || input === '') return null;
  const ref = maybeKeyVaultRef(input);
  if (ref) return ref;
  if (typeof input === 'string') {
    assertSecretSize(input, label);
    return encryptJson({ kind: 'pem', value: input });
  }
  if (typeof input === 'object') {
    const objRef = maybeKeyVaultRef(input);
    if (objRef) return objRef;
    if (typeof input.pem === 'string' && input.pem.trim()) {
      assertSecretSize(input.pem, label);
      return encryptJson({ kind: 'pem', value: input.pem });
    }
    if (typeof input.value === 'string' && input.value.trim()) {
      assertSecretSize(input.value, label);
      return encryptJson({ kind: 'pem', value: input.value });
    }
  }
  throw new Error(`${label} must be a PEM string or Key Vault reference`);
}

async function resolveStoredSecret(value: string | null | undefined): Promise<{ value: string | null; meta: SecretMeta }> {
  if (!value) return { value: null, meta: { source: 'none' } };
  if (isKeyVaultRef(value)) {
    const resolved = await resolveKeyVaultSecret(value);
    return {
      value: resolved.value,
      meta: { source: 'keyvault', ref: { provider: 'keyvault', ref: value, vault: resolved.meta.vault, name: resolved.meta.name, version: resolved.meta.version }, lastResolvedAt: new Date().toISOString(), lastResolvedVersion: resolved.meta.resolvedVersion || null, expiresOn: resolved.meta.expiresOn || null },
    };
  }
  if (isEncryptedPayload(value)) {
    const parsed = decryptJson<any>(value);
    if (parsed && typeof parsed === 'object' && typeof parsed.value === 'string') return { value: parsed.value, meta: { source: 'encrypted' } };
    if (typeof parsed === 'string') return { value: parsed, meta: { source: 'encrypted' } };
    // legacy JSON config payloads (old behavior) are handled by callers
    return { value: JSON.stringify(parsed), meta: { source: 'encrypted' } };
  }
  // plain string fallback (legacy/manual) - treat as literal
  return { value, meta: { source: 'encrypted' } };
}

export function describeStoredSecret(value: string | null | undefined): SecretMeta {
  if (!value) return { source: 'none' };
  if (isKeyVaultRef(value)) {
    try { return { source: 'keyvault', ref: parseKeyVaultRef(value) }; } catch { return { source: 'keyvault' }; }
  }
  if (isEncryptedPayload(value)) return { source: 'encrypted' };
  return { source: 'encrypted' };
}

export function encryptFhirAuthConfig(v: FhirAuthConfig | null | undefined): string | null {
  if (!v || v.mode === 'none') return null;
  if (v.mode === 'bearer') {
    const token = (v.token || '').trim();
    if (!token) return null;
    return isKeyVaultRef(token) ? token : encryptJson({ ...v, token });
  }
  if (v.mode === 'client_credentials') {
    const cfg: any = { ...v };
    if (cfg.clientSecret) cfg.clientSecret = maybeKeyVaultRef(cfg.clientSecret) || cfg.clientSecret;
    return encryptJson(cfg);
  }
  return encryptJson(v);
}

export async function decryptFhirAuthConfig(s: string | null | undefined): Promise<FhirAuthConfig> {
  if (!s) return { mode: 'none' };
  if (isKeyVaultRef(s)) {
    const resolved = await resolveKeyVaultSecret(s);
    // keyvault ref containing raw bearer token or JSON config
    try {
      const parsed = JSON.parse(resolved.value);
      if (parsed && typeof parsed === 'object' && parsed.mode) return normalizeFhirAuth(parsed);
    } catch { /* treat as bearer token */ }
    return { mode: 'bearer', token: resolved.value };
  }
  const raw = decryptJson<any>(s);
  const normalized = normalizeFhirAuth(raw);
  if (normalized.mode === 'client_credentials' && isKeyVaultRef(normalized.clientSecret)) {
    return { ...normalized, clientSecret: (await resolveKeyVaultSecret(normalized.clientSecret)).value };
  }
  return normalized;
}

function normalizeFhirAuth(raw: any): FhirAuthConfig {
  if (!raw || typeof raw !== 'object') return { mode: 'none' };
  if (raw.mode === 'bearer' && typeof raw.token === 'string') return { mode: 'bearer', token: raw.token };
  if (raw.mode === 'client_credentials' && raw.tokenUrl && raw.clientId && raw.clientSecret) {
    return { mode: 'client_credentials', tokenUrl: String(raw.tokenUrl), clientId: String(raw.clientId), clientSecret: String(raw.clientSecret), scope: raw.scope ? String(raw.scope) : undefined };
  }
  return { mode: 'none' };
}

export function encryptPacsAuthConfig(v: PacsAuthConfig | null | undefined): string | null {
  if (!v || v.mode === 'none') return null;
  if (v.mode === 'bearer') {
    const token = (v.token || '').trim();
    if (!token) return null;
    return isKeyVaultRef(token) ? token : encryptJson({ ...v, token });
  }
  if (v.mode === 'basic') {
    const cfg: any = { ...v };
    if (cfg.password) cfg.password = maybeKeyVaultRef(cfg.password) || cfg.password;
    return encryptJson(cfg);
  }
  return encryptJson(v);
}

export async function decryptPacsAuthConfig(s: string | null | undefined): Promise<PacsAuthConfig> {
  if (!s) return { mode: 'none' };
  if (isKeyVaultRef(s)) {
    const resolved = await resolveKeyVaultSecret(s);
    try {
      const parsed = JSON.parse(resolved.value);
      if (parsed && typeof parsed === 'object' && parsed.mode) return normalizePacsAuth(parsed);
    } catch { /* raw token */ }
    return { mode: 'bearer', token: resolved.value };
  }
  const raw = decryptJson<any>(s);
  const normalized = normalizePacsAuth(raw);
  if (normalized.mode === 'basic' && isKeyVaultRef(normalized.password)) {
    return { ...normalized, password: (await resolveKeyVaultSecret(normalized.password)).value };
  }
  return normalized;
}

function normalizePacsAuth(raw: any): PacsAuthConfig {
  if (!raw || typeof raw !== 'object') return { mode: 'none' };
  if (raw.mode === 'bearer' && typeof raw.token === 'string') return { mode: 'bearer', token: raw.token };
  if (raw.mode === 'basic' && typeof raw.username === 'string') return { mode: 'basic', username: raw.username, password: String(raw.password || '') };
  return { mode: 'none' };
}

/** Whitelist/normalize user-supplied HL7 + PACS mTLS settings before encryption (single source of truth for the PATCH route). */
export function normalizeHl7Config(input: any): Hl7Config {
  const cfg: any = {
    tls: Boolean(input?.tls),
    sendTimeoutMs: input?.sendTimeoutMs ? Math.min(30000, Math.max(1000, Number(input.sendTimeoutMs))) : undefined,
    expectAck: input?.expectAck !== false,
    note: typeof input?.note === 'string' ? input.note.slice(0, 200) : undefined,
  };
  const pickCertGroup = (obj: any, withServername: boolean) => {
    if (!obj || typeof obj !== 'object') return undefined;
    return {
      enabled: Boolean(obj.enabled),
      rejectUnauthorized: obj.rejectUnauthorized !== false,
      ...(withServername ? { servername: typeof obj.servername === 'string' ? obj.servername : undefined } : {}),
      certRef: obj.certRef || undefined,
      keyRef: obj.keyRef || undefined,
      caRef: obj.caRef || undefined,
      passphraseRef: obj.passphraseRef || undefined,
    };
  };
  const mtls = pickCertGroup(input?.mtls, true);
  if (mtls) cfg.mtls = mtls;
  // pacsMtls is canonical; pacsTls accepted as a legacy alias and normalized to pacsMtls by encryptHl7Config.
  const pacsMtls = pickCertGroup(input?.pacsMtls || input?.pacsTls, false);
  if (pacsMtls) cfg.pacsMtls = pacsMtls;
  return cfg as Hl7Config;
}

export function encryptHl7Config(v: Hl7Config | null | undefined): string | null {
  if (!v || Object.keys(v).length === 0) return null;
  const cfg: any = { ...v };
  if (cfg.mtls) {
    cfg.mtls = { ...cfg.mtls };
    if (cfg.mtls.certRef) cfg.mtls.certRef = encodeCertInput(cfg.mtls.certRef, 'HL7 mTLS certRef') || undefined;
    if (cfg.mtls.keyRef) cfg.mtls.keyRef = encodeCertInput(cfg.mtls.keyRef, 'HL7 mTLS keyRef') || undefined;
    if (cfg.mtls.caRef) cfg.mtls.caRef = encodeCertInput(cfg.mtls.caRef, 'HL7 mTLS caRef') || undefined;
    if (cfg.mtls.passphraseRef) cfg.mtls.passphraseRef = encodeSecretInput(String(cfg.mtls.passphraseRef), 'HL7 mTLS passphraseRef');
  }
  const pacsMtls = cfg.pacsMtls || cfg.pacsTls;
  if (pacsMtls) {
    const m = { ...pacsMtls };
    if (m.certRef) m.certRef = encodeCertInput(m.certRef, 'PACS mTLS certRef') || undefined;
    if (m.keyRef) m.keyRef = encodeCertInput(m.keyRef, 'PACS mTLS keyRef') || undefined;
    if (m.caRef) m.caRef = encodeCertInput(m.caRef, 'PACS mTLS caRef') || undefined;
    if (m.passphraseRef) m.passphraseRef = encodeSecretInput(String(m.passphraseRef), 'PACS mTLS passphraseRef');
    cfg.pacsMtls = m;
    delete cfg.pacsTls;
  }
  return encryptJson(cfg);
}

export async function decryptHl7Config(s: string | null | undefined): Promise<Hl7Config> {
  const raw = (decryptJson<any>(s) ?? {}) as Hl7Config;
  if ((raw as any)?.mtls) {
    (raw as any).mtls = { ...(raw as any).mtls };
    (raw as any).mtls.cert = await resolveMaybeSecretMaterial((raw as any).mtls.certRef);
    (raw as any).mtls.key = await resolveMaybeSecretMaterial((raw as any).mtls.keyRef);
    (raw as any).mtls.ca = await resolveMaybeSecretMaterial((raw as any).mtls.caRef);
    (raw as any).mtls.passphrase = await resolveMaybeSecretMaterial((raw as any).mtls.passphraseRef) || undefined;
  }
  if ((raw as any)?.pacsMtls) {
    (raw as any).pacsMtls = { ...(raw as any).pacsMtls };
    (raw as any).pacsMtls.cert = await resolveMaybeSecretMaterial((raw as any).pacsMtls.certRef);
    (raw as any).pacsMtls.key = await resolveMaybeSecretMaterial((raw as any).pacsMtls.keyRef);
    (raw as any).pacsMtls.ca = await resolveMaybeSecretMaterial((raw as any).pacsMtls.caRef);
    (raw as any).pacsMtls.passphrase = await resolveMaybeSecretMaterial((raw as any).pacsMtls.passphraseRef) || undefined;
  }
  return raw;
}

export type ResolvedCertMaterial = { cert?: string | null; key?: string | null; ca?: string | null; passphrase?: string | null; meta: { cert?: SecretMeta; key?: SecretMeta; ca?: SecretMeta; passphrase?: SecretMeta } };

export async function resolveCertRefBundle(refs: CertRef | null | undefined): Promise<ResolvedCertMaterial> {
  const out: ResolvedCertMaterial = { cert: null, key: null, ca: null, passphrase: null, meta: {} };
  if (!refs) return out;
  const cert = await resolveStoredSecret(refs.certRef || null); out.cert = cert.value; out.meta.cert = cert.meta;
  const key = await resolveStoredSecret(refs.keyRef || null); out.key = key.value; out.meta.key = key.meta;
  const ca = await resolveStoredSecret(refs.caRef || null); out.ca = ca.value; out.meta.ca = ca.meta;
  const pass = await resolveStoredSecret(refs.passphraseRef || null); out.passphrase = pass.value; out.meta.passphrase = pass.meta;
  return out;
}

async function resolveMaybeSecretMaterial(value: string | null | undefined): Promise<string | null> {
  if (!value) return null;
  // value may itself be a kv ref, encrypted payload, or plain PEM (legacy)
  const ref = maybeKeyVaultRef(value);
  if (ref) return (await resolveKeyVaultSecret(ref)).value;
  if (isEncryptedPayload(value)) {
    const parsed = decryptJson<any>(value);
    if (parsed && typeof parsed === 'object' && typeof parsed.value === 'string') return parsed.value;
    if (typeof parsed === 'string') return parsed;
    return null;
  }
  // plain PEM/string legacy
  return value;
}

export function summarizeFhirAuth(v: FhirAuthConfig) {
  if (v.mode === 'bearer') return { mode: v.mode, token: maskSecret(v.token) };
  if (v.mode === 'client_credentials') return { mode: v.mode, tokenUrl: v.tokenUrl, clientId: v.clientId, clientSecret: maskSecret(v.clientSecret), scope: v.scope || null };
  return { mode: 'none' };
}
export function summarizePacsAuth(v: PacsAuthConfig) {
  if (v.mode === 'bearer') return { mode: v.mode, token: maskSecret(v.token) };
  if (v.mode === 'basic') return { mode: v.mode, username: v.username, password: maskSecret(v.password) };
  return { mode: 'none' };
}

export function summarizeStoredAuthConfig(raw: string | null | undefined, kind: 'fhir' | 'pacs') {
  const meta = describeStoredSecret(raw);
  const base: any = { source: meta.source, ref: meta.ref ? redactSecretRef(meta.ref.ref) : null, version: meta.ref?.version || null };
  if (!raw) return { ...base, mode: 'none' };
  if (isKeyVaultRef(raw)) return { ...base, mode: 'keyvault-ref' };
  try {
    const parsed = decryptJson<any>(raw);
    if (parsed && typeof parsed === 'object') {
      if (kind === 'fhir') return { ...base, ...summarizeFhirAuth(normalizeFhirAuth(parsed)) };
      return { ...base, ...summarizePacsAuth(normalizePacsAuth(parsed)) };
    }
  } catch { /* ignore */ }
  return { ...base, mode: 'configured' };
}

export function summarizeHl7Config(raw: string | null | undefined, resolved?: Hl7Config | null) {
  const meta = describeStoredSecret(raw);
  const cfg = resolved || (raw && !isKeyVaultRef(raw) && isEncryptedPayload(raw) ? (decryptJson<Hl7Config>(raw) || {}) : {});
  const mtls = (cfg as any)?.mtls || {};
  const pacsMtls = (cfg as any)?.pacsMtls || (cfg as any)?.pacsTls || {};
  return {
    source: meta.source,
    tls: Boolean((cfg as any)?.tls),
    expectAck: (cfg as any)?.expectAck !== false,
    sendTimeoutMs: (cfg as any)?.sendTimeoutMs ?? null,
    mtls: {
      enabled: Boolean(mtls.enabled),
      rejectUnauthorized: mtls.rejectUnauthorized !== false,
      servername: mtls.servername || null,
      cert: describeStoredSecret(mtls.certRef),
      key: describeStoredSecret(mtls.keyRef),
      ca: describeStoredSecret(mtls.caRef),
      passphrase: describeStoredSecret(mtls.passphraseRef),
      hasCert: Boolean(mtls.certRef || mtls.cert),
      hasKey: Boolean(mtls.keyRef || mtls.key),
      hasCa: Boolean(mtls.caRef || mtls.ca),
    },
    pacsMtls: {
      enabled: Boolean(pacsMtls.enabled),
      rejectUnauthorized: pacsMtls.rejectUnauthorized !== false,
      cert: describeStoredSecret(pacsMtls.certRef),
      key: describeStoredSecret(pacsMtls.keyRef),
      ca: describeStoredSecret(pacsMtls.caRef),
      passphrase: describeStoredSecret(pacsMtls.passphraseRef),
      hasCert: Boolean(pacsMtls.certRef || pacsMtls.cert),
      hasKey: Boolean(pacsMtls.keyRef || pacsMtls.key),
      hasCa: Boolean(pacsMtls.caRef || pacsMtls.ca),
    },
  };
}

/** Non-secret rotation/resolution metadata for one stored value; never returns secret material. */
export async function probeSecretMeta(raw: string | null | undefined, prior?: SecretMeta | null, probeKeyVault = true): Promise<SecretMeta> {
  if (!raw) return { source: 'none' };
  const described = describeStoredSecret(raw);
  if (described.source === 'keyvault') {
    if (!probeKeyVault) return { ...described, configuredAt: prior?.configuredAt, rotatedAt: prior?.rotatedAt, lastResolvedAt: prior?.lastResolvedAt || null, lastResolvedVersion: prior?.lastResolvedVersion || described.ref?.version || null, expiresOn: prior?.expiresOn || null };
    try {
      const resolved = await resolveKeyVaultSecret(raw);
      return {
        source: 'keyvault',
        ref: described.ref,
        configuredAt: prior?.configuredAt,
        rotatedAt: prior?.rotatedAt,
        lastResolvedAt: new Date().toISOString(),
        lastResolvedVersion: resolved.meta.resolvedVersion || described.ref?.version || null,
        expiresOn: resolved.meta.expiresOn || null,
        lastError: null,
      };
    } catch (err: any) {
      return { ...described, configuredAt: prior?.configuredAt, rotatedAt: prior?.rotatedAt, lastResolvedAt: prior?.lastResolvedAt || null, lastError: String(err?.message || 'Key Vault resolution failed').slice(0, 200) };
    }
  }
  return { ...described, configuredAt: prior?.configuredAt, rotatedAt: prior?.rotatedAt, lastResolvedAt: new Date().toISOString(), lastResolvedVersion: null, expiresOn: null };
}

/** Build a redacted, non-secret rotation metadata record for all tenant integration secrets. */
export async function buildIntegrationSecretsMeta(tenant: any, opts?: { rotatedFields?: string[]; probeKeyVault?: boolean }): Promise<IntegrationSecretsMeta> {
  const prior: IntegrationSecretsMeta = (tenant?.integrationSecretsMeta as any) || { updatedAt: '' };
  const now = new Date().toISOString();
  const rotated = new Set(opts?.rotatedFields || []);
  const probe = opts?.probeKeyVault !== false;
  const fhirAuth = await probeSecretMeta(tenant?.fhirAuthEncrypted, prior.fhirAuth, probe);
  const pacsAuth = await probeSecretMeta(tenant?.pacsAuthEncrypted, prior.pacsAuth, probe);
  let hl7Cfg: any = null;
  if (tenant?.hl7ConfigEncrypted && !isKeyVaultRef(tenant.hl7ConfigEncrypted) && isEncryptedPayload(tenant.hl7ConfigEncrypted)) {
    try { hl7Cfg = decryptJson<any>(tenant.hl7ConfigEncrypted); } catch { /* ignore */ }
  }
  const certGroup = async (cfg: any, priorGroup?: any) => {
    if (!cfg) return undefined;
    return {
      cert: await probeSecretMeta(cfg.certRef, priorGroup?.cert, probe),
      key: await probeSecretMeta(cfg.keyRef, priorGroup?.key, probe),
      ca: await probeSecretMeta(cfg.caRef, priorGroup?.ca, probe),
      passphrase: await probeSecretMeta(cfg.passphraseRef, priorGroup?.passphrase, probe),
    };
  };
  const [hl7Mtls, pacsMtls] = await Promise.all([
    certGroup(hl7Cfg?.mtls, prior.hl7Mtls),
    certGroup(hl7Cfg?.pacsMtls || hl7Cfg?.pacsTls, prior.pacsMtls),
  ]);
  const meta: IntegrationSecretsMeta = { updatedAt: now, fhirAuth, pacsAuth };
  if (hl7Mtls) meta.hl7Mtls = hl7Mtls;
  if (pacsMtls) meta.pacsMtls = pacsMtls;
  // Preserve configuredAt/rotatedAt and stamp newly rotated fields (never store secret values)
  const stamp = (cur: any, prev: any, key: string) => {
    if (!cur || typeof cur !== 'object') return;
    if (cur.source) {
      const isRotated = rotated.has(key) || (['cert', 'key', 'ca', 'passphrase'].includes(key) && rotated.has('hl7Config'));
      cur.configuredAt = cur.configuredAt || prev?.configuredAt || (isRotated ? now : undefined);
      cur.rotatedAt = isRotated ? now : (prev?.rotatedAt || undefined);
      return;
    }
    for (const [k, v] of Object.entries(cur)) stamp(v, prev?.[k], k);
  };
  for (const [field, value] of Object.entries(meta as any)) stamp(value, (prior as any)[field], field);
  return meta;
}

export async function resolveTenantIntegrationSecrets(tenant: any) {
  const fhirAuth = await decryptFhirAuthConfig(tenant?.fhirAuthEncrypted);
  const pacsAuth = await decryptPacsAuthConfig(tenant?.pacsAuthEncrypted);
  const hl7Config = await decryptHl7Config(tenant?.hl7ConfigEncrypted);
  return { fhirAuth, pacsAuth, hl7Config };
}

export { isKeyVaultRef, isEncryptedPayload, makeKeyVaultRef, parseKeyVaultRef, redactSecretRef };
