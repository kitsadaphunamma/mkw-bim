import { describe, expect, it } from 'vitest';
import { guidePages, hasOwnGuide } from './GuideTh';

describe('MKW BIM guide in Thai', () => {
  it('lists its pages in order, each titled by its heading', () => {
    const pages = guidePages();
    expect(pages.length).toBeGreaterThanOrEqual(10);
    expect(pages[0].id.startsWith('01-')).toBe(true);
    expect(pages.every((p) => p.title.length > 0 && p.text.includes('#'))).toBe(true);
    expect(pages.some((p) => p.title.includes('MKW Pro'))).toBe(true);
  });
  it('opens only for the edition that names Thai as its language, while the interface is in Thai', () => {
    expect(hasOwnGuide('th', 'th')).toBe(true);
    expect(hasOwnGuide('en', 'th')).toBe(false);
    expect(hasOwnGuide('th', undefined)).toBe(false);
  });
});
