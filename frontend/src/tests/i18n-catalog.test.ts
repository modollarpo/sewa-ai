import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { translations, SUPPORTED_LANGUAGES, REVIEWED_LANGUAGES, type Language } from '../i18n/translations';

const languages = Object.keys(translations) as Language[];
const enKeys = Object.keys(translations.en).sort();
const nonEnglish = languages.filter((l) => l !== 'en');

const scriptPattern: Partial<Record<Language, RegExp>> = {
  ar: /[\u0600-\u06FF]/,
  hi: /[\u0900-\u097F]/,
  yo: /[\u00C0-\u1EFF]/,
};

describe('i18n catalogue', () => {
  it('source file is valid UTF-8 with no replacement characters', () => {
    const source = readFileSync(join(__dirname, '../i18n/translations.ts'), 'utf8');
    expect(source).not.toMatch(/\uFFFD/);
  });

  it('every supported language has a catalogue', () => {
    for (const lang of SUPPORTED_LANGUAGES) {
      expect(languages).toContain(lang.code);
    }
  });

  it.each(languages)('%s has exactly the English key set', (lang) => {
    expect(Object.keys(translations[lang]).sort()).toEqual(enKeys);
  });

  it.each(nonEnglish)('%s has no empty, replacement or placeholder values', (lang) => {
    for (const [key, value] of Object.entries(translations[lang])) {
      expect(value.trim(), `${lang}.${key}`).not.toBe('');
      expect(value, `${lang}.${key}`).not.toMatch(/\uFFFD/);
      expect(value, `${lang}.${key}`).not.toMatch(/\?/);
    }
  });

  it.each(Object.keys(scriptPattern) as Language[])('%s values use their own script', (lang) => {
    const pattern = scriptPattern[lang]!;
    const values = Object.values(translations[lang]);
    const withScript = values.filter((v) => pattern.test(v)).length;
    expect(withScript / values.length).toBeGreaterThan(0.9);
  });

  it('native names use the correct script and contain no placeholders', () => {
    for (const lang of SUPPORTED_LANGUAGES) {
      expect(lang.nativeName, lang.code).not.toMatch(/[?\uFFFD]/);
      const pattern = scriptPattern[lang.code];
      if (pattern) expect(lang.nativeName, lang.code).toMatch(pattern);
    }
  });


  it('only reviewed locales are exposed for selection and unreviewed drafts are hidden', () => {
    expect(REVIEWED_LANGUAGES.map((l) => l.code)).toEqual(['en']);
    for (const lang of SUPPORTED_LANGUAGES) {
      if (lang.code === 'en') expect(lang.reviewed).toBe(true);
      else expect(lang.reviewed, `${lang.code} must stay unreviewed until native-speaker sign-off`).toBe(false);
    }
  });

  it('patient/clinician language selector uses reviewed locales only', () => {
    const topNav = readFileSync(join(__dirname, '../components/layout/TopNav.tsx'), 'utf8');
    expect(topNav).toContain('REVIEWED_LANGUAGES');
    expect(topNav).not.toMatch(/const LANGS\s*=\s*SUPPORTED_LANGUAGES/);
  });

  it('UI i18n context never renders an unreviewed draft locale', () => {
    const ctx = readFileSync(join(__dirname, '../i18n/I18nContext.tsx'), 'utf8');
    expect(ctx).toContain('REVIEWED.has');
    expect(ctx).toMatch(/requested/);
  });
});
