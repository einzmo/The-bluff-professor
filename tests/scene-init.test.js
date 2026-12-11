import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

const html = await readFile(new URL('../index.html', import.meta.url), 'utf8');

test('mobileGPU remains in scope for all renderer quality settings', () => {
  const match = html.match(/function init\(canvas\)\s*\{([\s\S]*?)\n  \}\n\n  function resize/);
  assert.ok(match, 'Scene3D.init must exist');
  const body = match[1];
  assert.match(body, /const mobileGPU = matchMedia\(/);
  assert.ok(body.indexOf('const mobileGPU') < body.indexOf('try {'), 'mobileGPU must be declared outside the try block');
  assert.match(body, /renderer\.setPixelRatio\([^;]*mobileGPU/);
  assert.match(body, /key\.shadow\.mapSize\.set\(mobileGPU/);
});
