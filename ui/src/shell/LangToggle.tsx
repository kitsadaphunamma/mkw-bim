/**
 * One click between an edition's own language and English (MKW BIM: ไทย ⇄ EN), in the top bar and on the start screen.
 * Shown only by an edition whose brand names a language (products/<id>.json brand.lang); Lapin's own keeps its lists.
 */

import { Languages } from 'lucide-react';
import { brand } from '../platform/brand';
import { LANGUAGES, setLang, useLang, type Lang } from '../i18n';

export function LangToggle({ className }: { className?: string }) {
  const lang = useLang((s) => s.lang);
  const home = LANGUAGES.find((l) => l.id === brand.lang)?.id;
  if (!home || home === 'en') return null;
  const to: Lang = lang === home ? 'en' : home;
  const name = to === 'en' ? 'English' : LANGUAGES.find((l) => l.id === to)?.name ?? to;
  return (
    <button type="button" className={`lang-toggle${className ? ` ${className}` : ''}`} data-no-i18n data-action="lang-toggle"
      title={to === 'en' ? 'English' : name} aria-label={name} onClick={() => { void setLang(to); }}>
      <Languages size={14} aria-hidden />{to === 'en' ? 'EN' : name}
    </button>
  );
}
