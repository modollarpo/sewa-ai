// SEWA XAI ? settingsStore.ts
import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { normalizeLanguage, type SupportedLanguage } from '../i18n/language';

interface SettingsState {
  lang: SupportedLanguage;
  region: string;
  setLang: (l: string) => void;
  setRegion: (r: string) => void;
}

export const useSettingsStore = create<SettingsState>()(
  persist(
    (set) => ({
      lang: normalizeLanguage(typeof navigator !== 'undefined' ? navigator.language : 'en'),
      region: 'uk',
      setLang: (lang) => set({ lang: normalizeLanguage(lang) }),
      setRegion: (region) => set({ region }),
    }),
    {
      name: 'sewa-settings',
      version: 2,
      migrate: (state: any) => ({ ...state, lang: normalizeLanguage(state?.lang) }),
    }
  )
);
