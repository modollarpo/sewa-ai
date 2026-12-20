// SEWA XAI ? frontend/src/i18n/language.ts
// FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.
export const SUPPORTED_LANGUAGE_CODES = ['en', 'fr', 'yo', 'sw', 'ar', 'hi'] as const;
export type SupportedLanguage = (typeof SUPPORTED_LANGUAGE_CODES)[number];

const SUPPORTED = new Set<string>(SUPPORTED_LANGUAGE_CODES);

export function normalizeLanguage(value?: string | null): SupportedLanguage {
  const raw = (value || 'en').toLowerCase().trim();
  const base = raw.split(/[-_]/)[0];
  return (SUPPORTED.has(base) ? base : 'en') as SupportedLanguage;
}
