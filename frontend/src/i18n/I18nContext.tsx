// SEWA XAI ? frontend/src/i18n/I18nContext.tsx
import React, { createContext, useContext, useEffect } from 'react';
import { translations, SUPPORTED_LANGUAGES, type Language, type TranslationKey } from './translations';
import { useAuthStore } from '../store/authStore';
import { useSettingsStore } from '../store/settingsStore';

interface I18nContextType {
  t: (key: TranslationKey) => string;
  language: Language;
  isRTL: boolean;
  supportedLanguages: typeof SUPPORTED_LANGUAGES;
}

const I18nContext = createContext<I18nContextType | undefined>(undefined);

const SUPPORTED = new Set<string>(SUPPORTED_LANGUAGES.map((l) => l.code));
const REVIEWED = new Set<string>(SUPPORTED_LANGUAGES.filter((l) => l.reviewed).map((l) => l.code));
const RTL = new Set<string>(SUPPORTED_LANGUAGES.filter((l) => l.rtl).map((l) => l.code));

export const normalizeLanguage = (value?: string | null): Language => {
  const raw = (value || 'en').toLowerCase().trim();
  const base = raw.split(/[-_]/)[0];
  return (SUPPORTED.has(base) ? base : 'en') as Language;
};

export const I18nProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user } = useAuthStore();
  const { lang, setLang } = useSettingsStore();

  useEffect(() => {
    if (user?.language) {
      const normalized = normalizeLanguage(user.language);
      if (normalized !== lang) setLang(normalized);
    }
  }, [user?.language, lang, setLang]);

  const requested = normalizeLanguage(lang);
  // Unreviewed drafts must never render in patient/clinician-facing UI.
  const language = (REVIEWED.has(requested) ? requested : 'en') as Language;
  const isRTL = RTL.has(language);

  useEffect(() => {
    document.documentElement.setAttribute('dir', isRTL ? 'rtl' : 'ltr');
    document.documentElement.setAttribute('lang', language);
    document.documentElement.dataset.locale = language;
  }, [language, isRTL]);

  const t = (key: TranslationKey): string => {
    const dict = translations as Record<string, Record<string, string>>;
    return dict[language]?.[key] || dict.en[key] || key;
  };

  return (
    <I18nContext.Provider value={{ t, language, isRTL, supportedLanguages: SUPPORTED_LANGUAGES }}>
      {children}
    </I18nContext.Provider>
  );
};

export const useTranslation = () => {
  const context = useContext(I18nContext);
  if (!context) throw new Error('useTranslation must be used within an I18nProvider');
  return context;
};
