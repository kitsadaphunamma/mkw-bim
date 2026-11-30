import { renderToString } from 'react-dom/server';
import { expect, test } from 'vitest';
import { Markdown } from '../assistant/Markdown';
test('crlf and odd lines do not hang', () => {
  const h = renderToString(<Markdown text={'# หัว\r\n\r\n## ย่อย\r\nข้อความ\r\n- a\r\n#\r\n'} />);
  expect(h).toContain('ย่อย');
});
