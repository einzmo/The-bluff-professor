import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

const html = await readFile(new URL('../index.html', import.meta.url), 'utf8');
const generator = await readFile(new URL('../tools/generate_voice.py', import.meta.url), 'utf8');
const pkg = JSON.parse(await readFile(new URL('../package.json', import.meta.url), 'utf8'));
const research = await readFile(new URL('../HUMOUR_RESEARCH.md', import.meta.url), 'utf8');

test('comedy engine covers Malawi, premed, medical, campus and student-life themes', () => {
  for (const pool of ['malawi:', 'premed:', 'medschool:', 'campus:', 'school:', 'groupwork:', 'hostel:', 'transport:', 'data:', 'exams:', 'social:', 'chichewa:']) assert.ok(html.includes(pool), `Missing humour pool ${pool}`);
  assert.match(html, /Lines\.context\(c, right/);
  assert.match(html, /voiceParts\.push\(aside\)/);
});

test('medical cohort wording uses premeds, not first-year medical students', () => {
  assert.match(html, /Even the premeds know better/);
  assert.doesNotMatch(html, /Even first years know better/);
});

test('George is the default for complete speech generation', () => {
  assert.match(generator, /generate_all\(args\.voice or "bm_george"/);
  assert.match(pkg.scripts['voice:build'], /bm_george/);
});

test('research notes document provenance and Chichewa review safeguards', () => {
  assert.match(research, /University of Glasgow/);
  assert.match(research, /Social Weekend/);
  assert.match(research, /fluent Malawian speaker review/);
  assert.match(research, /not quotations from students or copied social-media posts/);
});
