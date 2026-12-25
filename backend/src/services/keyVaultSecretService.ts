// SEWA XAI - backend/src/services/keyVaultSecretService.ts
// Resolves integration secrets from Azure Key Vault using Managed Identity / DefaultAzureCredential.
// Reference format (stored in DB instead of ciphertext):
//   kv:<secret-name>
//   kv:<secret-name>@<version>
//   kv://<vault-name-or-uri>/<secret-name>
//   kv://<vault-name-or-uri>/<secret-name>@<version>
// Backward compat: values starting with "v1:" are app-encrypted ciphertext handled by crypto.ts.

import { config } from '../config/env';
import { logger } from '../utils/logger';

export type SecretRefMeta = {
  provider: 'keyvault';
  ref: string;
  vault: string | null;
  name: string;
  version: string | null;
};

const KV_PREFIX = 'kv:';
const KV_URI_PREFIX = 'kv://';

export function isKeyVaultRef(value: string | null | undefined): boolean {
  if (!value) return false;
  return value.startsWith(KV_PREFIX) || value.startsWith(KV_URI_PREFIX);
}

export function isEncryptedPayload(value: string | null | undefined): boolean {
  return Boolean(value && value.startsWith('v1:'));
}

function defaultVaultName(): string | null {
  if (config.AZURE_KEY_VAULT_NAME) return config.AZURE_KEY_VAULT_NAME;
  const uri = config.AZURE_KEY_VAULT_URI;
  if (!uri) return null;
  try {
    const host = new URL(uri).hostname;
    return host.split('.')[0] || null;
  } catch {
    return null;
  }
}

function vaultUrl(vault: string): string {
  if (/^https?:\/\//i.test(vault)) return vault.replace(/\/+$/, '');
  if (vault.includes('.')) return `https://${vault.replace(/^https?:\/\//, '')}`;
  return `https://${vault}.vault.azure.net`;
}

export function parseKeyVaultRef(ref: string): SecretRefMeta {
  const raw = ref.trim();
  if (raw.startsWith(KV_URI_PREFIX)) {
    const rest = raw.slice(KV_URI_PREFIX.length);
    const slash = rest.indexOf('/');
    if (slash <= 0) throw new Error('Invalid Key Vault reference: expected kv://<vault>/<secret>');
    const vaultPart = rest.slice(0, slash);
    const namePart = rest.slice(slash + 1);
    const [name, version] = namePart.split('@');
    if (!name) throw new Error('Invalid Key Vault reference: secret name missing');
    return { provider: 'keyvault', ref: raw, vault: vaultPart, name, version: version || null };
  }
  if (raw.startsWith(KV_PREFIX)) {
    const rest = raw.slice(KV_PREFIX.length);
    if (rest.includes('/')) {
      const [vaultPart, namePart] = rest.split('/', 2);
      const [name, version] = (namePart || '').split('@');
      if (!vaultPart || !name) throw new Error('Invalid Key Vault reference');
      return { provider: 'keyvault', ref: raw, vault: vaultPart, name, version: version || null };
    }
    const [name, version] = rest.split('@');
    if (!name) throw new Error('Invalid Key Vault reference: secret name missing');
    return { provider: 'keyvault', ref: raw, vault: defaultVaultName(), name, version: version || null };
  }
  throw new Error('Not a Key Vault reference');
}

export function makeKeyVaultRef(name: string, opts?: { vault?: string | null; version?: string | null }): string {
  const safeName = (name || '').trim();
  if (!/^[A-Za-z0-9-]{1,127}$/.test(safeName)) throw new Error('Invalid Key Vault secret name (alphanumerics and hyphens only)');
  const version = opts?.version?.trim() || '';
  const vault = opts?.vault?.trim() || '';
  if (vault) return `kv://${vault}/${safeName}${version ? `@${version}` : ''}`;
  return `kv:${safeName}${version ? `@${version}` : ''}`;
}

export function redactSecretRef(value: string | null | undefined): string | null {
  if (!value) return null;
  if (isKeyVaultRef(value)) {
    try {
      const m = parseKeyVaultRef(value);
      return `kv:${m.vault ? m.vault + '/' : ''}${m.name}${m.version ? '@' + m.version : ''}`;
    } catch { return 'kv:***'; }
  }
  if (isEncryptedPayload(value)) return 'encrypted:v1';
  return '***';
}

type SecretClientLike = { getSecret(name: string, options?: { version?: string }): Promise<{ value?: string; properties?: { version?: string; expiresOn?: Date; updatedOn?: Date; enabled?: boolean } }> };
const clientCache = new Map<string, SecretClientLike>();

async function getSecretClient(vault: string): Promise<SecretClientLike> {
  const url = vaultUrl(vault);
  const cached = clientCache.get(url);
  if (cached) return cached;
  let DefaultAzureCredential: any;
  let SecretClient: any;
  try {
    ({ DefaultAzureCredential } = await import('@azure/identity'));
  } catch {
    throw new Error('Key Vault reference configured but @azure/identity is not installed');
  }
  try {
    ({ SecretClient } = await import('@azure/keyvault-secrets'));
  } catch {
    throw new Error('Key Vault reference configured but @azure/keyvault-secrets is not installed');
  }
  const credential = new DefaultAzureCredential();
  const client: SecretClientLike = new SecretClient(url, credential);
  clientCache.set(url, client);
  return client;
}

export async function resolveKeyVaultSecret(ref: string): Promise<{ value: string; meta: SecretRefMeta & { resolvedVersion?: string | null; expiresOn?: string | null; updatedOn?: string | null } }> {
  const meta = parseKeyVaultRef(ref);
  const vault = meta.vault || defaultVaultName();
  if (!vault) throw new Error('Key Vault reference has no vault and AZURE_KEY_VAULT_NAME/URI is not configured');
  const client = await getSecretClient(vault);
  const res = await client.getSecret(meta.name, meta.version ? { version: meta.version } : undefined);
  if (!res.value) throw new Error(`Key Vault secret ${meta.name} has no value`);
  logger.info(`[KeyVault] resolved secret ref ${meta.name} (vault=${vault}, version=${res.properties?.version || meta.version || 'latest'})`);
  return {
    value: res.value,
    meta: {
      ...meta,
      vault,
      resolvedVersion: res.properties?.version || meta.version || null,
      expiresOn: res.properties?.expiresOn ? res.properties.expiresOn.toISOString() : null,
      updatedOn: res.properties?.updatedOn ? res.properties.updatedOn.toISOString() : null,
    },
  };
}
