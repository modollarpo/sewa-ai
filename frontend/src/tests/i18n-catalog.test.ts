import { describe, expect, it } from 'vitest';
import { translations, SUPPORTED_LANGUAGES, type Language } from '../i18n/translations';

const languages = Object.keys(translations) as Language[];
const enKeys = Object.keys(translations.en).sort();

describe('i18n catalogue', () => {
  it('every supported language has a catalogue', () => {
    for (const lang of SUPPORTED_LANGUAGES) {
      expect(languages).toContain(lang.code);
    }
  });

  it.each(languages)('%s has exactly the English key set', (lang) => {
    expect(Object.keys(translations[lang]).sort()).toEqual(enKeys);
  });

  it.each(languages.filter((l) => l !== 'en'))('%s has no empty or corrupted values', (lang) => {
    for (const [key, value] of Object.entries(translations[lang])) {
      expect(value.trim(), `${lang}.${key}`).not.toBe('');
      // Replacement-char or mojibake fingerprints from a lossy re-encode.
      expect(value, `${lang}.${key}`).not.toMatch(/\uFFFD/);
      expect(value, `${lang}.${key}`).not.toMatch(/\?\?/);
    }
  });

  it('native names are not lossy-encoded', () => {
    for (const lang of SUPPORTED_LANGUAGES) {
      expect(lang.nativeName, lang.code).not.toMatch(/\?/);
    }
  });
});
