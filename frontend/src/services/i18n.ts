// SEWA XAI ? frontend/src/services/i18n.ts
// Compatibility layer. Prefer `useTranslation()` from ../i18n/I18nContext.
// FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.
import { translations, type Language, type TranslationKey } from '../i18n/translations';

export const TRANSLATIONS = translations;

export const getTranslation = (lang: string, key: string): string => {
  const language = (Object.prototype.hasOwnProperty.call(translations, lang) ? lang : 'en') as Language;
  const dict = translations[language] as Record<string, string>;
  const en = translations.en as Record<string, string>;
  return dict[key] || en[key] || key;
};

export type { Language, TranslationKey };
