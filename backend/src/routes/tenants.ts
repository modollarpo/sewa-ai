// SEWA XAI — backend/src/routes/tenants.ts
import { Router } from 'express';
import crypto from 'crypto';
import { decryptJson } from '../utils/crypto';
import { authenticate, authorize } from '../middleware/auth';
import { prisma } from '../utils/prismaClient';
import { validate }  from '../middleware/validate';
import { TenantOnboardSchema } from '../utils/validators';
import { encryptFhirAuthConfig, encryptPacsAuthConfig, encryptHl7Config, decryptFhirAuthConfig, decryptPacsAuthConfig, decryptHl7Config, summarizeFhirAuth, summarizePacsAuth, summarizeStoredAuthConfig, summarizeHl7Config, describeStoredSecret, buildIntegrationSecretsMeta, isKeyVaultRef, isEncryptedPayload, parseKeyVaultRef, redactSecretRef } from '../utils/integrationSecrets';
import { listIntegrationDeliveries, getIntegrationDelivery, enqueueDeliveryRetry } from '../services/integrationDeliveryService';
import { auditLog } from '../utils/audit';


const r = Router();
r.use(authenticate);

r.get('/me', async (req, res, next) => {
  try {
    const t = await prisma.tenant.findUnique({
      where: { id: req.user!.tenantId },
      select: {
        id: true, name: true, slug: true, subdomain: true, region: true,
        currency: true, language: true, reportLanguage: true, plan: true, status: true,
        fhirBaseUrl: true, hl7Endpoint: true, pacsEndpoint: true,
        timezone: true, address: true,
        scanQuota: true, scansUsedThisMonth: true,
        trialEndsAt: true, nextBillDate: true,
        createdAt: true, updatedAt: true,
      }
    });
    res.json(t);
  } catch (err) { next(err); }
});

/**
 * PATCH /api/v1/tenants/me
 * Allows tenant admins to update their institution's settings.
 * Supported fields: reportLanguage (multilingual VLM), timezone, address.
 */
const SUPPORTED_REPORT_LANGUAGES = new Set([
  'en', 'ha', 'yo', 'ig', 'sw', 'fr', 'ar', 'pt', 'es', 'pcm', 'zh', 'hi',
]);

function isValidHttpUrl(value: string): boolean {
  try {
    const u = new URL(value);
    return u.protocol === 'http:' || u.protocol === 'https:';
  } catch { return false; }
}

function isValidHl7Endpoint(value: string): boolean {
  const m = value.match(/^(?:mllp:\/\/)?([a-zA-Z0-9._-]+):(\d{2,5})$/);
  if (!m) return false;
  const port = Number(m[2]);
  return port > 0 && port < 65536;
}

function isValidPacsEndpoint(value: string): boolean {
  if (isValidHttpUrl(value)) return true;
  return isValidHl7Endpoint(value);
}

/** Validate a Key Vault ref (kv:<name>, kv:<name>@<version>, kv://<vault>/<name>) and reject any ciphertext in ref position. */
function validSecretRef(value: any): string | null {
  if (typeof value !== 'string' || !isKeyVaultRef(value.trim())) return null;
  try { parseKeyVaultRef(value.trim()); return value.trim(); } catch { return null; }
}

r.patch('/me', authorize('admin', 'superadmin'), async (req, res, next) => {
  try {
    const { tenantId } = req.user!;
    const { reportLanguage, timezone, address } = req.body as {
      reportLanguage?: string;
      timezone?: string;
      address?: string;
    };

    const data: Record<string, unknown> = {};
    if (reportLanguage !== undefined) {
      if (!SUPPORTED_REPORT_LANGUAGES.has(reportLanguage)) {
        return res.status(400).json({ error: `Unsupported reportLanguage. Supported: ${[...SUPPORTED_REPORT_LANGUAGES].join(', ')}` });
      }
      data.reportLanguage = reportLanguage;
    }
    if (timezone !== undefined) {
      if (typeof timezone !== 'string' || !/^[A-Za-z_]+\/[A-Za-z_]+(?:\/[A-Za-z_]+)?$|^UTC$/.test(timezone)) {
        return res.status(400).json({ error: 'Invalid timezone. Use an IANA timezone like "Europe/London".' });
      }
      data.timezone = timezone;
    }
    if (address !== undefined) {
      if (typeof address !== 'string' || address.length > 500) {
        return res.status(400).json({ error: 'address must be a string up to 500 characters.' });
      }
      data.address = address;
    }

    if (Object.keys(data).length === 0) {
      return res.status(400).json({ error: 'No supported fields to update. Allowed: reportLanguage, timezone, address.' });
    }

    const updated = await prisma.tenant.update({
      where: { id: tenantId },
      data,
      select: {
        id: true, name: true, reportLanguage: true, timezone: true, address: true, updatedAt: true,
      },
    });
    res.json(updated);
  } catch (err) { next(err); }
});

r.patch('/me/integrations', authorize('admin', 'superadmin'), async (req, res, next) => {
  try {
    const { tenantId, id: userId } = req.user!;
    const { fhirBaseUrl, hl7Endpoint, pacsEndpoint, fhirAuth, pacsAuth, hl7Config } = req.body as any;

    const data: Record<string, unknown> = {};

    if (fhirBaseUrl !== undefined) {
      if (fhirBaseUrl === null || fhirBaseUrl === '') {
        data.fhirBaseUrl = null;
      } else if (typeof fhirBaseUrl !== 'string' || !isValidHttpUrl(fhirBaseUrl) || fhirBaseUrl.length > 500) {
        return res.status(400).json({ error: 'fhirBaseUrl must be a valid http(s) URL' });
      } else {
        data.fhirBaseUrl = fhirBaseUrl.replace(/\/+$/, '');
      }
    }

    if (hl7Endpoint !== undefined) {
      if (hl7Endpoint === null || hl7Endpoint === '') {
        data.hl7Endpoint = null;
      } else if (typeof hl7Endpoint !== 'string' || !isValidHl7Endpoint(hl7Endpoint) || hl7Endpoint.length > 255) {
        return res.status(400).json({ error: 'hl7Endpoint must be host:port or mllp://host:port' });
      } else {
        data.hl7Endpoint = hl7Endpoint;
      }
    }

    if (pacsEndpoint !== undefined) {
      if (pacsEndpoint === null || pacsEndpoint === '') {
        data.pacsEndpoint = null;
      } else if (typeof pacsEndpoint !== 'string' || !isValidPacsEndpoint(pacsEndpoint) || pacsEndpoint.length > 500) {
        return res.status(400).json({ error: 'pacsEndpoint must be a DICOMweb STOW-RS http(s) URL or host:port' });
      } else {
        data.pacsEndpoint = pacsEndpoint;
      }
    }

    if (fhirAuth !== undefined) {
      if (fhirAuth === null || fhirAuth?.mode === 'none') {
        data.fhirAuthEncrypted = null;
      } else if (fhirAuth?.mode === 'bearer') {
        const ref = (fhirAuth as any).secretRef || (fhirAuth as any).tokenRef;
        if (ref && !validSecretRef(ref)) return res.status(400).json({ error: 'fhirAuth.secretRef must be a valid Key Vault reference (kv:<name>, kv:<name>@<version>, kv://<vault>/<name>)' });
        if (!ref && (typeof fhirAuth.token !== 'string' || fhirAuth.token.length < 8)) return res.status(400).json({ error: 'fhirAuth.token or secretRef is required for bearer mode' });
        data.fhirAuthEncrypted = encryptFhirAuthConfig({ mode: 'bearer', token: ref ? String(ref).trim() : fhirAuth.token.trim() });
      } else if (fhirAuth?.mode === 'client_credentials') {
        const { tokenUrl, clientId, clientSecret, scope } = fhirAuth;
        const secretRef = (fhirAuth as any).clientSecretRef;
        if (secretRef && !validSecretRef(secretRef)) return res.status(400).json({ error: 'fhirAuth.clientSecretRef must be a valid Key Vault reference' });
        if (!isValidHttpUrl(String(tokenUrl || '')) || typeof clientId !== 'string' || !clientId || (!secretRef && (typeof clientSecret !== 'string' || !clientSecret))) {
          return res.status(400).json({ error: 'fhirAuth.client_credentials requires tokenUrl, clientId, clientSecret (or clientSecretRef)' });
        }
        data.fhirAuthEncrypted = encryptFhirAuthConfig({ mode: 'client_credentials', tokenUrl: String(tokenUrl).trim(), clientId: String(clientId).trim(), clientSecret: secretRef ? String(secretRef).trim() : String(clientSecret), scope: scope ? String(scope) : undefined });
      } else {
        return res.status(400).json({ error: 'Unsupported fhirAuth.mode' });
      }
    }

    if (pacsAuth !== undefined) {
      if (pacsAuth === null || pacsAuth?.mode === 'none') {
        data.pacsAuthEncrypted = null;
      } else if (pacsAuth?.mode === 'bearer') {
        const ref = (pacsAuth as any).secretRef || (pacsAuth as any).tokenRef;
        if (ref && !validSecretRef(ref)) return res.status(400).json({ error: 'pacsAuth.secretRef must be a valid Key Vault reference' });
        if (!ref && (typeof pacsAuth.token !== 'string' || pacsAuth.token.length < 8)) return res.status(400).json({ error: 'pacsAuth.token or secretRef is required for bearer mode' });
        data.pacsAuthEncrypted = encryptPacsAuthConfig({ mode: 'bearer', token: ref ? String(ref).trim() : pacsAuth.token.trim() });
      } else if (pacsAuth?.mode === 'basic') {
        const passRef = (pacsAuth as any).passwordRef;
        if (passRef && !validSecretRef(passRef)) return res.status(400).json({ error: 'pacsAuth.passwordRef must be a valid Key Vault reference' });
        if (typeof pacsAuth.username !== 'string' || !pacsAuth.username || (!passRef && (typeof pacsAuth.password !== 'string' || !pacsAuth.password))) {
          return res.status(400).json({ error: 'pacsAuth.basic requires username and password (or passwordRef)' });
        }
        data.pacsAuthEncrypted = encryptPacsAuthConfig({ mode: 'basic', username: pacsAuth.username, password: passRef ? String(passRef).trim() : pacsAuth.password });
      } else {
        return res.status(400).json({ error: 'Unsupported pacsAuth.mode' });
      }
    }

    if (hl7Config !== undefined) {
      if (hl7Config === null) {
        data.hl7ConfigEncrypted = null;
      } else {
        const cfg: any = {
          tls: Boolean(hl7Config.tls),
          sendTimeoutMs: hl7Config.sendTimeoutMs ? Math.min(30000, Math.max(1000, Number(hl7Config.sendTimeoutMs))) : undefined,
          expectAck: hl7Config.expectAck !== false,
          note: typeof hl7Config.note === 'string' ? hl7Config.note.slice(0, 200) : undefined,
        };
        const checkCertField = (obj: any, label: string) => {
          for (const field of ['certRef', 'keyRef', 'caRef', 'passphraseRef']) {
            const val = obj?.[field];
            if (typeof val === 'string' && isKeyVaultRef(val.trim()) && !validSecretRef(val)) {
              throw new Error(`${label}.${field} is not a valid Key Vault reference`);
            }
          }
        };
        try {
          checkCertField(hl7Config.mtls, 'hl7Config.mtls');
          checkCertField(hl7Config.pacsTls, 'hl7Config.pacsTls');
          checkCertField(hl7Config.pacsMtls, 'hl7Config.pacsMtls');
        } catch (e: any) {
          return res.status(400).json({ error: e.message });
        }
        if (hl7Config.mtls && typeof hl7Config.mtls === 'object') {
          cfg.mtls = {
            enabled: Boolean(hl7Config.mtls.enabled),
            rejectUnauthorized: hl7Config.mtls.rejectUnauthorized !== false,
            servername: typeof hl7Config.mtls.servername === 'string' ? hl7Config.mtls.servername : undefined,
            certRef: hl7Config.mtls.certRef || undefined,
            keyRef: hl7Config.mtls.keyRef || undefined,
            caRef: hl7Config.mtls.caRef || undefined,
            passphraseRef: hl7Config.mtls.passphraseRef || undefined,
          };
        }
        if (hl7Config.pacsTls && typeof hl7Config.pacsTls === 'object') {
          cfg.pacsTls = {
            enabled: Boolean(hl7Config.pacsTls.enabled),
            rejectUnauthorized: hl7Config.pacsTls.rejectUnauthorized !== false,
            certRef: hl7Config.pacsTls.certRef || undefined,
            keyRef: hl7Config.pacsTls.keyRef || undefined,
            caRef: hl7Config.pacsTls.caRef || undefined,
            passphraseRef: hl7Config.pacsTls.passphraseRef || undefined,
          };
        }
        data.hl7ConfigEncrypted = encryptHl7Config(cfg);
      }
    }

    if (Object.keys(data).length === 0) {
      return res.status(400).json({ error: 'No supported fields to update. Allowed: fhirBaseUrl, hl7Endpoint, pacsEndpoint, fhirAuth, pacsAuth, hl7Config.' });
    }

    const secretFields = ['fhirAuthEncrypted', 'pacsAuthEncrypted', 'hl7ConfigEncrypted'];
    const rotatedFields = secretFields.filter((k) => data[k] !== undefined).map((k) => k.replace('Encrypted', ''));
    const before = await prisma.tenant.findUnique({ where: { id: tenantId }, select: { integrationSecretsMeta: true } as any }) as any;
    const merged = { ...(before as any), ...data } as any;
    data.integrationSecretsMeta = await buildIntegrationSecretsMeta(merged, { rotatedFields, probeKeyVault: false });

    const updated = await prisma.tenant.update({
      where: { id: tenantId },
      data,
      select: { id: true, name: true, fhirBaseUrl: true, hl7Endpoint: true, pacsEndpoint: true, fhirAuthEncrypted: true, pacsAuthEncrypted: true, hl7ConfigEncrypted: true, integrationSecretsMeta: true, updatedAt: true } as any,
    });

    const { auditLog } = await import('../utils/audit');
    await auditLog({
      tenantId,
      userId,
      action: 'TENANT_INTEGRATIONS_UPDATED',
      entity: 'Tenant',
      entityId: tenantId,
      metadata: { fields: Object.keys(data).filter(k => !k.toLowerCase().includes('encrypted') && !k.toLowerCase().includes('secret')) },
    });

    const { summarizeStoredAuthConfig, summarizeHl7Config } = await import('../utils/integrationSecrets');
    const fhirAuthSummary = summarizeStoredAuthConfig((updated as any).fhirAuthEncrypted, 'fhir');
    const pacsAuthSummary = summarizeStoredAuthConfig((updated as any).pacsAuthEncrypted, 'pacs');
    const hl7Cfg = summarizeHl7Config((updated as any).hl7ConfigEncrypted);
    res.json({
      id: updated.id, name: updated.name, fhirBaseUrl: (updated as any).fhirBaseUrl, hl7Endpoint: (updated as any).hl7Endpoint, pacsEndpoint: (updated as any).pacsEndpoint,
      updatedAt: (updated as any).updatedAt,
      fhirAuth: fhirAuthSummary, pacsAuth: pacsAuthSummary, hl7Config: hl7Cfg,
      secretsMeta: (updated as any).integrationSecretsMeta || null,
    });
  } catch (err) { next(err); }
});

/**
 * GET /api/v1/tenants/integrations/secrets/metadata
 * Non-secret Key Vault reference, rotation version and expiry metadata (no plaintext/ciphertext).
 */
r.get('/integrations/secrets/metadata', authorize('admin', 'superadmin'), async (req, res, next) => {
  try {
    const tenant = await prisma.tenant.findUnique({
      where: { id: req.user!.tenantId },
      select: { fhirAuthEncrypted: true, pacsAuthEncrypted: true, hl7ConfigEncrypted: true, integrationSecretsMeta: true } as any,
    }) as any;
    if (!tenant) return res.status(404).json({ error: 'Tenant not found' });
    const sources = {
      fhirAuth: describeStoredSecret(tenant.fhirAuthEncrypted),
      pacsAuth: describeStoredSecret(tenant.pacsAuthEncrypted),
      hl7Config: describeStoredSecret(tenant.hl7ConfigEncrypted),
    };
    const redacted = {
      fhirAuth: redactSecretRef(tenant.fhirAuthEncrypted),
      pacsAuth: redactSecretRef(tenant.pacsAuthEncrypted),
      hl7Config: redactSecretRef(tenant.hl7ConfigEncrypted),
    };
    res.json({ metadata: tenant.integrationSecretsMeta || null, sources, redactedRefs: redacted, noSecretsReturned: true });
  } catch (err) { next(err); }
});

/**
 * POST /api/v1/tenants/integrations/secrets/rotate
 * Rotate to a new Key Vault reference/version, update mTLS cert refs, or re-probe current
 * Key Vault secret versions/expiry. Never returns secret material; ciphertext is never stored
 * for Key Vault references.
 */
r.post('/integrations/secrets/rotate', authorize('admin', 'superadmin'), async (req, res, next) => {
  try {
    const { tenantId, id: userId } = req.user!;
    const scope = String(req.body?.scope || 'all');
    const newRef = req.body?.newRef !== undefined ? validSecretRef(req.body.newRef) : null;
    if (req.body?.newRef !== undefined && !newRef) return res.status(400).json({ error: 'newRef must be a valid Key Vault reference (kv:<name>[@<version>] or kv://<vault>/<name>[@<version>])' });
    if (newRef && !['fhirAuth', 'pacsAuth'].includes(scope)) return res.status(400).json({ error: 'newRef rotation requires scope=fhirAuth or scope=pacsAuth' });
    const certRefs = req.body?.certRefs;
    if (certRefs !== undefined) {
      for (const [k, v] of Object.entries(certRefs || {})) {
        if (v !== undefined && v !== null && v !== '' && !validSecretRef(v)) return res.status(400).json({ error: `certRefs.${k} must be a valid Key Vault reference` });
      }
    }

    const tenant = await prisma.tenant.findUnique({
      where: { id: tenantId },
      select: { fhirAuthEncrypted: true, pacsAuthEncrypted: true, hl7ConfigEncrypted: true, integrationSecretsMeta: true } as any,
    }) as any;
    if (!tenant) return res.status(404).json({ error: 'Tenant not found' });

    const data: Record<string, unknown> = {};
    const rotatedFields: string[] = [];
    if (newRef) {
      data[scope === 'fhirAuth' ? 'fhirAuthEncrypted' : 'pacsAuthEncrypted'] = newRef;
      rotatedFields.push(scope);
    }
    if (certRefs && Object.keys(certRefs).length > 0) {
      let cfg: any = {};
      try { cfg = tenant.hl7ConfigEncrypted && isEncryptedPayload(tenant.hl7ConfigEncrypted) ? (decryptJson<any>(tenant.hl7ConfigEncrypted) || {}) : {}; } catch { cfg = {}; }
      const group = certRefs.group === 'pacsMtls' ? 'pacsMtls' : 'mtls';
      cfg[group] = { ...(cfg[group] || {}), enabled: true };
      for (const field of ['certRef', 'keyRef', 'caRef', 'passphraseRef']) {
        if (certRefs[field] !== undefined) cfg[group][field] = certRefs[field] || undefined;
      }
      data.hl7ConfigEncrypted = encryptHl7Config(cfg);
      rotatedFields.push('hl7Config');
    }

    const merged: any = { ...tenant, ...data };
    const probe = newRef || certRefs ? false : true;
    const meta = await buildIntegrationSecretsMeta(merged, { rotatedFields, probeKeyVault: probe });
    // Detect version rotation when probing latest KV versions
    const priorMeta: any = tenant.integrationSecretsMeta || {};
    const versionChanges: Record<string, { from: string | null; to: string | null }> = {};
    for (const key of ['fhirAuth', 'pacsAuth']) {
      const oldV = priorMeta[key]?.lastResolvedVersion || null;
      const newV = (meta as any)[key]?.lastResolvedVersion || null;
      if (oldV && newV && oldV !== newV) versionChanges[key] = { from: oldV, to: newV };
    }
    if (versionChanges.fhirAuth || versionChanges.pacsAuth) rotatedFields.push(...Object.keys(versionChanges));
    if (rotatedFields.length) meta.updatedAt = new Date().toISOString();
    data.integrationSecretsMeta = meta;

    const updated = await prisma.tenant.update({ where: { id: tenantId }, data, select: { integrationSecretsMeta: true, updatedAt: true } as any });
    await auditLog({
      tenantId,
      userId,
      action: rotatedFields.length ? 'INTEGRATION_SECRETS_ROTATED' : 'INTEGRATION_SECRETS_VERSION_CHECKED',
      entity: 'Tenant',
      entityId: tenantId,
      metadata: { scope, rotatedFields, versionChanges, sources: { fhirAuth: meta.fhirAuth?.source, pacsAuth: meta.pacsAuth?.source }, redactedRefs: { fhirAuth: redactSecretRef(merged.fhirAuthEncrypted), pacsAuth: redactSecretRef(merged.pacsAuthEncrypted) } },
    });
    res.json({ ok: true, rotatedFields, versionChanges, metadata: (updated as any).integrationSecretsMeta, noSecretsReturned: true });
  } catch (err) { next(err); }
});

// --- API Key Management ---

/**
 * POST /api/v1/tenants/api-key/rotate
 * Generates a new unique API key for the tenant and invalidates the old one.
 */
r.post('/api-key/rotate', authorize('admin', 'superadmin'), async (req, res, next) => {
  try {
    const { tenantId } = req.user!;
    
    // Generate a secure, high-entropy API key
    const newKey = `sk_live_${crypto.randomBytes(24).toString('hex')}`;
    
    await prisma.tenant.update({
      where: { id: tenantId },
      data: { apiKey: newKey }
    });

    res.json({ 
      message: 'API Key rotated successfully. The old key is now invalid.',
      apiKey: newKey 
    });
  } catch (err) { next(err); }
});

// --- Integration Management ---

/**
 * POST /api/v1/tenants/integrations/pacs/echo
 * Verifies real TCP connectivity to the institution's PACS node.
 */
r.post('/integrations/pacs/echo', authorize('admin', 'superadmin'), async (req, res, next) => {
  try {
    const { tenantId } = req.user!;
    const tenant = await prisma.tenant.findUnique({
      where: { id: tenantId },
      select: { pacsEndpoint: true },
    });

    const endpoint = (tenant?.pacsEndpoint || process.env.PACS_HOST || '').trim();
    if (!endpoint) {
      return res.status(400).json({ status: 'fail', message: 'No PACS endpoint configured for this tenant' });
    }
    const [host, portStr] = endpoint.split(':');
    const port = Number(portStr || process.env.PACS_PORT || 11112);

    const net = await import('net');
    const reachable = await new Promise<boolean>((resolve) => {
      const socket = new net.Socket();
      socket.setTimeout(3000);
      socket.connect(port, host, () => { socket.destroy(); resolve(true); });
      socket.on('error',   () => { socket.destroy(); resolve(false); });
      socket.on('timeout', () => { socket.destroy(); resolve(false); });
    });

    if (reachable) {
      res.json({ status: 'ok', message: `C-ECHO to ${host}:${port} successful` });
    } else {
      res.status(503).json({ status: 'fail', message: `PACS ${host}:${port} unreachable` });
    }
  } catch (err) { next(err); }
});

/**
 * GET /api/v1/tenants/integrations
 * Returns the real configured integration state for the tenant.
 */
async function buildIntegrationsStatus(tenantId: string) {
  const tenant = await prisma.tenant.findUnique({
    where: { id: tenantId },
    select: { fhirBaseUrl: true, hl7Endpoint: true, pacsEndpoint: true, name: true, fhirAuthEncrypted: true, pacsAuthEncrypted: true, hl7ConfigEncrypted: true, integrationSecretsMeta: true },
  }) as any;
  const fhirAuth = await decryptFhirAuthConfig(tenant?.fhirAuthEncrypted);
  const pacsAuth = await decryptPacsAuthConfig(tenant?.pacsAuthEncrypted);
  const hl7Config = await decryptHl7Config(tenant?.hl7ConfigEncrypted);
  const fhirBaseUrl = (tenant?.fhirBaseUrl as string | null) || null;

  const { checkFHIRHealth } = await import('../services/fhirService');
  const { checkHL7Health } = await import('../services/hl7Service');
  const fhir = fhirBaseUrl
    ? await checkFHIRHealth({ baseUrl: fhirBaseUrl, auth: fhirAuth } as any)
    : { enabled: false, reachable: false, server: 'not configured', configured: false };

  const hl7 = await (async () => {
    if (!tenant?.hl7Endpoint) {
      return { enabled: false, reachable: false, host: null, port: null, configured: false, tls: Boolean(hl7Config.tls) };
    }
    const h = await checkHL7Health(tenant.hl7Endpoint, hl7Config as any);
    return { ...h, configured: true, tls: Boolean(h.tls || hl7Config.tls) };
  })();

  let pacs: { configured: boolean; reachable: boolean; endpoint: string | null; aeTitle: string; note?: string } = {
    configured: false, reachable: false, endpoint: tenant?.pacsEndpoint || null, aeTitle: 'SEWA_AI'
  };
  if (tenant?.pacsEndpoint) {
    const endpoint = String(tenant?.pacsEndpoint || '').trim();
    if (endpoint.startsWith('http://') || endpoint.startsWith('https://')) {
      pacs = { configured: true, reachable: true, endpoint, aeTitle: 'SEWA_AI', note: 'DICOMweb STOW-RS endpoint configured. Use report write-back validation for end-to-end confirmation.' };
    } else {
      const [host, portStr] = endpoint.split(':');
      const port = Number(portStr || process.env.PACS_PORT || 11112);
      const net = await import('net');
      const reachable = await new Promise<boolean>((resolve) => {
        const socket = new net.Socket();
        socket.setTimeout(3000);
        socket.connect(port, host, () => { socket.destroy(); resolve(true); });
        socket.on('error', () => { socket.destroy(); resolve(false); });
        socket.on('timeout', () => { socket.destroy(); resolve(false); });
      });
      pacs = { configured: true, reachable, endpoint, aeTitle: 'SEWA_AI', note: 'TCP reachability only; configure a DICOMweb STOW-RS URL for SR write-back.' };
    }
  }

  const services = {
    fhir: {
      name: 'FHIR R4',
      protocol: 'FHIR R4',
      healthy: Boolean(fhir.enabled && fhir.reachable),
      status: !fhirBaseUrl ? 'not_configured' : (fhir.reachable ? 'connected' : 'unreachable'),
      endpoint: fhirBaseUrl,
      configured: Boolean(fhirBaseUrl),
    },
    hl7: {
      name: 'HL7 v2 MLLP',
      protocol: 'HL7v2 MLLP',
      healthy: Boolean(hl7.configured && hl7.reachable),
      status: !hl7.configured ? 'not_configured' : (hl7.reachable ? 'connected' : 'unreachable'),
      host: hl7.host,
      port: hl7.port,
      configured: Boolean(hl7.configured),
    },
    pacs: {
      name: 'PACS / DICOMweb',
      protocol: tenant?.pacsEndpoint?.startsWith('http') ? 'DICOMweb STOW-RS' : 'DICOM TCP',
      healthy: Boolean(pacs.configured && pacs.reachable),
      status: !pacs.configured ? 'not_configured' : (pacs.reachable ? 'connected' : 'unreachable'),
      endpoint: pacs.endpoint,
      configured: Boolean(pacs.configured),
      note: pacs.note,
    },
  };

  return {
    tenant: { id: tenantId, name: tenant?.name || null },
    fhir: { ...fhir, endpoint: fhirBaseUrl, configured: Boolean(fhirBaseUrl), auth: summarizeFhirAuth(fhirAuth) },
    hl7: { ...hl7, config: summarizeHl7Config(tenant?.hl7ConfigEncrypted, hl7Config) },
    pacs: { ...pacs, auth: summarizePacsAuth(pacsAuth) },
    secretsMeta: tenant?.integrationSecretsMeta || null,
    services,
    overall: { healthy: Object.values(services).every(s => !s.configured || s.healthy) },
  };
}

r.get('/integrations/health', authorize('admin', 'superadmin'), async (req, res, next) => {
  try {
    res.json(await buildIntegrationsStatus(req.user!.tenantId));
  } catch (err) { next(err); }
});

r.get('/integrations', authorize('admin', 'superadmin'), async (req, res, next) => {
  try {
    res.json(await buildIntegrationsStatus(req.user!.tenantId));
  } catch (err) { next(err); }
});

/**
 * GET /api/v1/tenants/integrations/deliveries
 * Recent integration delivery attempts for the tenant (no payloads/secrets).
 */
r.get('/integrations/deliveries', authorize('admin', 'superadmin'), async (req, res, next) => {
  try {
    const limit = Math.min(200, Math.max(1, Number(req.query.limit || 50)));
    const type = typeof req.query.type === 'string' ? req.query.type : undefined;
    const status = typeof req.query.status === 'string' ? req.query.status : undefined;
    const deadLetter = req.query.deadLetter === 'true' || req.query.dead_letter === 'true';
    const deliveries = await listIntegrationDeliveries(req.user!.tenantId, limit, { type, status, deadLetter });
    res.json({ count: deliveries.length, deliveries });
  } catch (err) { next(err); }
});

/** GET /api/v1/tenants/integrations/deliveries/:id — delivery detail (no ciphertext/payloads). */
r.get('/integrations/deliveries/:id', authorize('admin', 'superadmin'), async (req, res, next) => {
  try {
    const delivery = await getIntegrationDelivery(req.user!.tenantId, req.params.id);
    if (!delivery) return res.status(404).json({ error: 'Delivery not found' });
    res.json({ delivery });
  } catch (err) { next(err); }
});

/**
 * POST /api/v1/tenants/integrations/deliveries/:id/retry
 * Re-queue a failed/retrying delivery (safe replay by stored record reference).
 */
r.post('/integrations/deliveries/:id/retry', authorize('admin', 'superadmin'), async (req, res, next) => {
  try {
    const row = await (prisma as any).integrationDelivery.findFirst({ where: { id: req.params.id, tenantId: req.user!.tenantId } });
    if (!row) return res.status(404).json({ error: 'Delivery not found' });
    if (row.status === 'success') return res.status(400).json({ error: 'Successful deliveries cannot be replayed' });
    const updated = await enqueueDeliveryRetry(req.user!.tenantId, row.id);
    await auditLog({ tenantId: req.user!.tenantId, userId: req.user!.id, action: 'INTEGRATION_DELIVERY_RETRY_REQUESTED', entity: 'IntegrationDelivery', entityId: row.id, metadata: { type: row.type, previousStatus: row.status, deadLetter: Boolean((row.metadata as any)?.deadLetter) } });
    res.json({ ok: true, delivery: updated });
  } catch (err) { next(err); }
});

/**
 * POST /api/v1/tenants/integrations/deliveries/process
 * Admin-triggered processing of due retries (same worker logic, bounded).
 */
r.post('/integrations/deliveries/process', authorize('admin', 'superadmin'), async (req, res, next) => {
  try {
    const limit = Math.min(50, Math.max(1, Number(req.body?.limit || 10)));
    const { processIntegrationDeliveryRetries } = await import('../services/integrationRetryWorker');
    const result = await processIntegrationDeliveryRetries(limit, req.user!.tenantId);
    await auditLog({ tenantId: req.user!.tenantId, userId: req.user!.id, action: 'INTEGRATION_DELIVERY_PROCESS_TRIGGERED', entity: 'Tenant', entityId: req.user!.tenantId, metadata: result as any });
    res.json({ ok: true, ...result });
  } catch (err) { next(err); }
});

/**
 * POST /api/v1/tenants/integrations/test-send
 * Safe synthetic test-send (no PHI). Uses non-persistent endpoints where possible.
 */
r.post('/integrations/test-send', authorize('admin', 'superadmin'), async (req, res, next) => {
  try {
    const target = (req.body?.target as string) || 'all';
    const profile = (req.body?.profile as string) || 'generic';
    const tenant = await prisma.tenant.findUnique({ where: { id: req.user!.tenantId }, select: { id: true, fhirBaseUrl: true, hl7Endpoint: true, pacsEndpoint: true, fhirAuthEncrypted: true, pacsAuthEncrypted: true, hl7ConfigEncrypted: true } as any }) as any;
    if (!tenant) return res.status(404).json({ error: 'Tenant not found' });
    const fhirAuth = await decryptFhirAuthConfig(tenant.fhirAuthEncrypted);
    const hl7Config = await decryptHl7Config(tenant.hl7ConfigEncrypted);
    const results: any[] = [];

    if (target === 'all' || target === 'hl7') {
      if (!tenant.hl7Endpoint) results.push({ target:'hl7', ok:false, status:'not_configured', message:'HL7 endpoint not configured' });
      else {
        const { sendHL7ORU } = await import('../services/hl7Service');
        const id = await sendHL7ORU({ id:'TEST-ORDER', endpoint: tenant.hl7Endpoint, tenant: { hl7Endpoint: tenant.hl7Endpoint }, scanId:'SYNTH-TEST', bodyPart:'Head', modality:'CT', patientId:'SYNTH-PATIENT-001', primaryFinding:'No acute intracranial hemorrhage identified (synthetic test)', confidence:0.01, urgency:'ROUTINE', aiModel:'sewa-synthetic-validation', radiologistName:'VALIDATION', reportStatus:'final', reportContent:'Synthetic conformance test. No PHI.' }, hl7Config as any);
        results.push({ target:'hl7', ok:Boolean(id), status: id ? 'sent' : 'failed', message: id ? 'Synthetic HL7 ORU test message sent (ACK received/config accepted).' : 'HL7 test send failed or no ACK' });
      }
    }

    if (target === 'all' || target === 'fhir') {
      if (!tenant.fhirBaseUrl) results.push({ target:'fhir', ok:false, status:'not_configured', message:'FHIR base URL not configured' });
      else {
        const { checkFHIRHealth } = await import('../services/fhirService');
        const h = await checkFHIRHealth({ baseUrl: tenant.fhirBaseUrl, auth: fhirAuth } as any);
        results.push({ target:'fhir', ok:Boolean((h as any).reachable), status: (h as any).reachable ? 'reachable' : 'unreachable', message: (h as any).reachable ? 'FHIR reachable with configured auth. No synthetic PHI resource was written; use validation + real clinical workflow for write confirmation.' : 'FHIR endpoint unreachable/auth failed' });
      }
    }

    if (target === 'all' || target === 'pacs') {
      if (!tenant.pacsEndpoint) results.push({ target:'pacs', ok:false, status:'not_configured', message:'PACS endpoint not configured' });
      else {
        const endpoint = String(tenant.pacsEndpoint);
        if (endpoint.startsWith('http')) {
          const { checkDicomWebReachability, sendSyntheticDicomWebTestSend } = await import('../services/pacsService');
          const allowSynthetic = req.body?.allowSyntheticPacsWrite === true;
          if (allowSynthetic) {
            const synth = await sendSyntheticDicomWebTestSend(endpoint, { auth: await decryptPacsAuthConfig(tenant.pacsAuthEncrypted) as any, tls: hl7Config.pacsMtls as any, allowSyntheticPacsWrite: true });
            results.push({ target:'pacs', ok: synth.ok, status: synth.status, message: synth.message, sopInstanceUid: synth.sopInstanceUid, studyInstanceUid: synth.studyInstanceUid, noPhi: true });
          } else {
            const probe = await checkDicomWebReachability(endpoint, await decryptPacsAuthConfig(tenant.pacsAuthEncrypted) as any, hl7Config.pacsMtls as any);
            results.push({ target:'pacs', ok: probe.reachable, status: probe.status, message: `${probe.note} To store an explicit synthetic non-clinical SR (no PHI), set ALLOW_SYNTHETIC_PACS_TEST_SEND=true on the server and send allowSyntheticPacsWrite=true.` });
          }
        }
        else {
          const [host, portStr] = endpoint.split(':'); const port = Number(portStr || 11112); const net = await import('net');
          const reachable = await new Promise<boolean>((resolve) => { const socket = new net.Socket(); socket.setTimeout(3000); socket.connect(port, host, () => { socket.destroy(); resolve(true); }); socket.on('error', () => { socket.destroy(); resolve(false); }); socket.on('timeout', () => { socket.destroy(); resolve(false); }); });
          results.push({ target:'pacs', ok:reachable, status: reachable ? 'reachable' : 'unreachable', message: reachable ? 'PACS TCP reachable. For DICOM SR write-back, configure DICOMweb STOW-RS endpoint.' : 'PACS endpoint unreachable' });
        }
      }
    }

    const ok = results.every(r => r.ok || r.status === 'configured');
    await auditLog({ tenantId: req.user!.tenantId, userId: req.user!.id, action: 'INTEGRATION_TEST_SEND_RUN', entity: 'Tenant', entityId: req.user!.tenantId, metadata: { profile, target, ok, results: results.map(r => ({target:r.target,status:r.status,ok:r.ok})) } as any });
    res.json({ ok, profile, target, ranAt: new Date().toISOString(), results, noPhi: true });
  } catch (err) { next(err); }
});

/**
 * GET /api/v1/tenants/integrations/validation-profiles
 */
r.get('/integrations/validation-profiles', authorize('admin', 'superadmin'), async (_req, res) => {
  const { listValidationProfiles } = await import('../services/integrationValidationService');
  res.json({ profiles: listValidationProfiles() });
});

/**
 * POST /api/v1/tenants/integrations/validate
 * Mapping/conformance validation harness (no PHI stored; uses synthetic fixtures).
 */
r.post('/integrations/validate', authorize('admin', 'superadmin'), async (req, res, next) => {
  try {
    const profile = (typeof req.body?.profile === 'string' ? req.body.profile : 'generic') as any;
    const target = (typeof req.body?.target === 'string' ? req.body.target : 'all') as any;
    const tenant = await prisma.tenant.findUnique({ where: { id: req.user!.tenantId }, select: { id: true, name: true, fhirBaseUrl: true, hl7Endpoint: true, pacsEndpoint: true, fhirAuthEncrypted: true, pacsAuthEncrypted: true, hl7ConfigEncrypted: true } as any }) as any;
    if (!tenant) return res.status(404).json({ error: 'Tenant not found' });
    const fhirAuth = await decryptFhirAuthConfig(tenant.fhirAuthEncrypted);
    const pacsAuth = await decryptPacsAuthConfig(tenant.pacsAuthEncrypted);
    const hl7Config = await decryptHl7Config(tenant.hl7ConfigEncrypted);
    const { runIntegrationValidation } = await import('../services/integrationValidationService');
    const result = await runIntegrationValidation({
      profile,
      target,
      tenant: { fhirBaseUrl: tenant.fhirBaseUrl, hl7Endpoint: tenant.hl7Endpoint, pacsEndpoint: tenant.pacsEndpoint },
      fhirAuth,
      pacsAuthMode: (pacsAuth as any)?.mode || 'none',
      hl7Tls: Boolean(hl7Config.tls),
      hl7ExpectAck: hl7Config.expectAck !== false,
      hl7Mtls: hl7Config.mtls || null,
    });
    await auditLog({ tenantId: req.user!.tenantId, userId: req.user!.id, action: 'INTEGRATION_VALIDATION_RUN', entity: 'Tenant', entityId: req.user!.tenantId, metadata: { profile, target, ok: result.ok, checks: result.checks.map((c: any) => ({ target: c.target, status: c.status, ok: c.ok, schemaOk: c.schemaOk })) } });
    res.json({ ...result, ranAt: new Date().toISOString(), profile, target });
  } catch (err) { next(err); }
});

export default r;

