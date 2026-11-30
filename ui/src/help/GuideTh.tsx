/**
 * MKW BIM's own user guide in Thai, inside the app and offline (help/guide-th/*.md, one page a file, in order of their names):
 * Help → User guide opens it while the interface is in the edition's language (brand.lang "th"); the full guide on the web
 * (English) stays one click away. Written for MKW BIM: its template, its buttons (MKW, MKW Pro) and Thai practice.
 */

import { useMemo, useState } from 'react';
import { createPortal } from 'react-dom';
import { BookOpen, ExternalLink, X } from 'lucide-react';
import { Markdown } from '../assistant/Markdown';
import { useDialogFocus, useEscapeClose } from '../shell/dialogFocus';
import { openLink } from '../shell/support';

const RAW = import.meta.glob('./guide-th/*.md', { query: '?raw', import: 'default', eager: true }) as Record<string, string>;

export interface GuidePage { id: string; title: string; text: string }

/** The pages, in the order of their file names (01-…, 02-…), each titled by its first heading. */
export function guidePages(raw: Record<string, string> = RAW): GuidePage[] {
  return Object.keys(raw).sort().map((path) => {
    const text = raw[path].replace(/\r\n?/g, '\n');
    const id = path.replace(/^.*\//, '').replace(/\.md$/, '');
    const title = /^#\s+(.+)$/m.exec(text)?.[1]?.trim() ?? id.replace(/^\d+-/, '');
    return { id, title, text };
  });
}

/** Whether the edition has a guide of its own in a language (only Thai, for MKW BIM). */
export const hasOwnGuide = (lang: string, brandLang?: string): boolean => lang === 'th' && brandLang === 'th' && guidePages().length > 0;

export function GuideTh({ onClose }: { onClose: () => void }) {
  const pages = useMemo(() => guidePages(), []);
  const [at, setAt] = useState(0);
  const focus = useDialogFocus<HTMLDivElement>();
  useEscapeClose(onClose);
  const page = pages[at];
  // On the page itself (a portal to <body>), never inside the top bar that opens it: the bar measures itself to fit its
  // tools, and a window-sized dialog inside it made that measuring loop until the window ran out of memory.
  return createPortal(
    <div className="dialog-backdrop" role="dialog" aria-label="คู่มือ MKW BIM" tabIndex={-1} ref={focus} data-no-i18n>
      <div className="dialog guide-th">
        <header className="dialog-head">
          <span className="panel-title"><BookOpen size={15} aria-hidden /> คู่มือ MKW BIM (ภาษาไทย)</span>
          <button type="button" className="icon" onClick={onClose} title="ปิด"><X size={15} /></button>
        </header>
        <div className="guide-th-body">
          <nav className="guide-th-nav" aria-label="หัวข้อ">
            {pages.map((p, i) => (
              <button type="button" key={p.id} className={i === at ? 'on' : ''} aria-current={i === at ? 'page' : undefined}
                data-guide-page={p.id} onClick={() => setAt(i)}>{i + 1}. {p.title.replace(/^คู่มือ MKW BIM ภาษาไทย$/, 'ยินดีต้อนรับ')}</button>
            ))}
          </nav>
          <article className="guide-th-page md">{page && <Markdown text={page.text} />}</article>
        </div>
        <footer className="guide-th-foot">
          <button type="button" className="btn" disabled={at === 0} onClick={() => setAt(at - 1)}>‹ ก่อนหน้า</button>
          <button type="button" className="btn" disabled={at >= pages.length - 1} onClick={() => setAt(at + 1)}>ถัดไป ›</button>
          <span className="spacer" />
          <button type="button" className="btn" onClick={() => openLink('guide')}><ExternalLink size={13} aria-hidden /> คู่มือฉบับเต็ม (เว็บ ภาษาอังกฤษ)</button>
        </footer>
      </div>
    </div>,
    document.body,
  );
}
