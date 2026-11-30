/** A submenu: an item that opens a menu beside it (File → Import ▸, Help → Language ▸). */

import { useLayoutEffect, useRef, useState } from 'react';
import { ChevronRight } from 'lucide-react';

/**
 * A submenu of a menu (File → Import, Help → Language): it opens beside its item on hover, a click, Enter or the right arrow, and closes on the
 * left arrow or Escape (focus back on the item). It is placed by the item's box (fixed), so the menu's own scrolling does not clip it.
 */
export function MenuSub({ label, children, toLeft }: { label: string; children: React.ReactNode; /** Opens to the left of its item (a menu at the window's right edge). */ toLeft?: boolean }) {
  const [open, setOpen] = useState(false);
  const [at, setAt] = useState<React.CSSProperties>({ visibility: 'hidden' });
  const item = useRef<HTMLButtonElement>(null);
  const box = useRef<HTMLDivElement>(null);
  const closing = useRef<number | undefined>(undefined);
  const cancelClose = () => { if (closing.current !== undefined) { window.clearTimeout(closing.current); closing.current = undefined; } };
  const show = () => { cancelClose(); setOpen(true); };
  // Leaving the item on the way to the submenu must not close it: a short grace, cancelled when the pointer arrives.
  const leave = () => { cancelClose(); closing.current = window.setTimeout(() => { closing.current = undefined; setOpen(false); }, 350); };
  useLayoutEffect(() => () => cancelClose(), []);
  // Placed against its item once its size is known: beside it (left or right, whichever fits), kept on screen, and corrected for an
  // ancestor that makes "fixed" relative to itself (a transform or filter), so it always touches its item.
  useLayoutEffect(() => {
    if (!open) { setAt({ visibility: 'hidden' }); return; }
    const r = item.current?.getBoundingClientRect();
    const b = box.current;
    if (!r || !b) return;
    const w = b.offsetWidth, h = b.offsetHeight;
    const right = r.right - 2, left = r.left - w + 2;
    const fitsRight = right + w <= window.innerWidth, fitsLeft = left >= 0;
    let x = toLeft ? (fitsLeft ? left : fitsRight ? right : 0) : (fitsRight ? right : fitsLeft ? left : Math.max(0, window.innerWidth - w));
    let y = Math.max(0, Math.min(r.top - 6, window.innerHeight - h - 4));
    b.style.left = x + 'px'; b.style.top = y + 'px';
    const got = b.getBoundingClientRect();
    x += x - got.left; y += y - got.top;
    setAt({ left: x, top: y });
  }, [open, toLeft]);
  const onKey = (e: React.KeyboardEvent) => {
    if (e.key === 'ArrowRight' || e.key === 'Enter' || e.key === ' ') {
      if (e.target !== item.current) return;
      e.preventDefault(); show();
      requestAnimationFrame(() => box.current?.querySelector<HTMLElement>('[role=menuitem]')?.focus());
    } else if (e.key === 'ArrowLeft' || e.key === 'Escape') {
      if (!open) return;
      e.preventDefault(); e.stopPropagation(); cancelClose(); setOpen(false); item.current?.focus();
    } else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      const inside = box.current?.contains(e.target as Node);
      if (!inside) return;
      const items = [...box.current!.querySelectorAll<HTMLElement>('[role=menuitem]:not(:disabled)')];
      const i = items.indexOf(e.target as HTMLElement);
      e.preventDefault();
      items[(i + (e.key === 'ArrowDown' ? 1 : -1) + items.length) % items.length]?.focus();
    }
  };
  return (
    <div className="menu-sub" data-menu-sub-of={label} onMouseEnter={show} onMouseLeave={leave} onKeyDown={onKey}>
      <button type="button" role="menuitem" data-menu-sub={label} ref={item} className={open ? 'open' : undefined} aria-haspopup="menu" aria-expanded={open} onClick={show}>{label}<ChevronRight size={13} aria-hidden /></button>
      {open && <div className="menu sub" role="menu" ref={box} style={at} onMouseEnter={cancelClose} onMouseLeave={leave}>{children}</div>}
    </div>
  );
}
