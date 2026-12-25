// SEWA XAI - backend/src/utils/crypto.ts
// AES-256-GCM encryption for tenant integration secrets at rest.
// Uses ENCRYPTION_KEY (required env). Never log plaintext secrets.

import crypto from 'crypto';
import { config } from '../config/env';

const ALGO = 'aes-256-gcm' as const;
const IV_BYTES = 12;

function getKey(): Buffer {
  const raw = config.ENCRYPTION_KEY;
  if (!raw || raw.length < 32) throw new Error('ENCRYPTION_KEY is missing or too short (min 32 chars)');
  if (/^[0-9a-fA-F]{64}$/.test(raw)) return Buffer.from(raw, 'hex');
  try { const b = Buffer.from(raw, 'base64'); if (b.length === 32) return b; } catch { /* ignore */ }
  return crypto.createHash('sha256').update(raw, 'utf8').digest();
}

export function encryptString(plaintext: string): string {
  const key = getKey() as any;
  const iv = crypto.randomBytes(IV_BYTES) as any;
  const cipher: any = (crypto as any).createCipheriv(ALGO, key, iv);
  const enc = Buffer.concat([cipher.update(plaintext, 'utf8'), cipher.final()]);
  const tag = cipher.getAuthTag();
  return `v1:${Buffer.from(iv).toString('base64')}:${Buffer.from(tag).toString('base64')}:${enc.toString('base64')}`;
}

export function decryptString(payload: string): string {
  if (!payload) return '';
  if (!payload.startsWith('v1:')) throw new Error('Unsupported encrypted payload format');
  const [, ivB64, tagB64, dataB64] = payload.split(':');
  if (!ivB64 || !tagB64 || !dataB64) throw new Error('Invalid encrypted payload');
  const key = getKey() as any;
  const decipher: any = (crypto as any).createDecipheriv(ALGO, key, Buffer.from(ivB64, 'base64'));
  decipher.setAuthTag(Buffer.from(tagB64, 'base64'));
  const out = Buffer.concat([decipher.update(Buffer.from(dataB64, 'base64')), decipher.final()]);
  return out.toString('utf8');
}

export function encryptJson(value: unknown): string { return encryptString(JSON.stringify(value ?? null)); }
export function decryptJson<T = unknown>(payload: string | null | undefined): T | null {
  if (!payload) return null;
  return JSON.parse(decryptString(payload)) as T;
}
export function maskSecret(value: string | null | undefined): string | null {
  if (!value) return null;
  if (value.length <= 6) return '***';
  return `${value.slice(0, 2)}***${value.slice(-2)}`;
}
