import { readFileSync } from 'node:fs';
import { expect, test } from 'vitest';

// An unclosed block (a @media missing its brace) silently swallowed every rule after it.
test('theme.css closes every block it opens', () => {
  const css = readFileSync(new URL('./theme.css', import.meta.url), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '');
  let depth = 0;
  for (const ch of css) { if (ch === '{') depth++; else if (ch === '}') depth--; expect(depth).toBeGreaterThanOrEqual(0); }
  expect(depth).toBe(0);
});
