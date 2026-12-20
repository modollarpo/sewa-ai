// SEWA XAI ? frontend/src/services/autoTranslate.ts
// Optional machine-translation for dynamic/non-critical UI content.
// Do NOT use for regulated clinical report content without human review.
// FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.
import { apiClient } from './apiClient';
import { normalizeLanguage, type SupportedLanguage } from '../i18n/language';

const cache = new Map<string, string>();

export async function autoTranslateText(text: string, targetLang: string, source = 'en'): Promise<{ text: string; machineTranslated: boolean }> {
  const target = normalizeLanguage(targetLang);
  const src = normalizeLanguage(source);
  const clean = (text || '').trim();
  if (!clean || target === src) return { text, machineTranslated: false };
  const key = `${src}|${target}|${clean}`;
  const hit = cache.get(key);
  if (hit) return { text: hit, machineTranslated: true };
  try {
    const res = await apiClient.post('/ai/azure-translate', { text: clean, target, source: src });
    const translated = res.data?.translatedText || res.data?.text || clean;
    cache.set(key, translated);
    return { text: translated, machineTranslated: true };
  } catch {
    return { text, machineTranslated: false }; // fail safe: show original
  }
}
