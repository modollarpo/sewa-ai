// SEWA XAI ? AutoTranslateText.tsx
// Renders source text immediately, then optionally machine-translates dynamic/non-clinical text.
// Fails safe to original text. FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.
import React, { useEffect, useState } from 'react';
import { useSettingsStore } from '../../store/settingsStore';
import { autoTranslateText } from '../../services/autoTranslate';

export function AutoTranslateText({ text, source = 'en', className }: { text: string; source?: string; className?: string }) {
  const lang = useSettingsStore((s) => s.lang);
  const [out, setOut] = useState(text);
  useEffect(() => {
    let alive = true;
    setOut(text);
    if (!text || lang === source) return;
    autoTranslateText(text, lang, source).then((r) => { if (alive) setOut(r.text); });
    return () => { alive = false; };
  }, [text, lang, source]);
  return <span className={className}>{out}</span>;
}
