import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

const html = await readFile(new URL('../index.html', import.meta.url), 'utf8');
const lab = await readFile(new URL('../voice-lab.html', import.meta.url), 'utf8');
const generator = await readFile(new URL('../tools/generate_voice.py', import.meta.url), 'utf8');
const manifest = JSON.parse(await readFile(new URL('../voice-assets/manifest.json', import.meta.url), 'utf8'));

test('game has no browser-side neural model, WebGPU, or WASM inference', () => {
  assert.doesNotMatch(html, /kokoro-js|KokoroTTS|onnxruntime|navigator\.gpu|device:\s*['"]webgpu|device:\s*['"]wasm/i);
  assert.doesNotMatch(lab, /kokoro-js|KokoroTTS|onnxruntime|navigator\.gpu/i);
});

test('game loads a static manifest and plays saved audio clips', () => {
  assert.match(html, /voice-assets\/manifest\.json/);
  assert.match(html, /new Audio\(\)/);
  assert.match(html, /player\.play\(\)/);
  assert.match(html, /voiceParts: \[c\.t, intro\]/);
  assert.match(html, /voiceParts\.push\(tag\)/);
});

test('voice studio auditions four saved British male samples without inference', () => {
  for (const id of ['bm_george', 'bm_fable', 'bm_daniel', 'bm_lewis']) assert.match(lab, new RegExp(id));
  assert.match(lab, /voice-assets\/auditions\/manifest\.json/);
  assert.match(lab, /<audio class="sample" controls/);
  assert.doesNotMatch(lab, /import\('https:\/\/cdn\.jsdelivr\.net/);
});

test('batch generator renders on CPU and writes a ready manifest', () => {
  assert.match(generator, /KPipeline\(lang_code="b", device="cpu"\)/);
  assert.match(generator, /bm_george/);
  assert.match(generator, /bm_fable/);
  assert.match(generator, /generate_all\(args\.voice or \"bm_george\"/);
  assert.match(lab, /localStorage\.getItem\('bp_voice_choice'\)\|\|'bm_george/);
  assert.match(generator, /bm_daniel/);
  assert.match(generator, /bm_lewis/);
  assert.match(generator, /"ready": True/);
  assert.match(generator, /--samples/);
  assert.match(generator, /--all/);
});

test('fresh checkout has a safe not-yet-generated manifest', () => {
  assert.equal(manifest.ready, false);
  assert.equal(manifest.clip_count, 0);
  assert.deepEqual(manifest.clips, {});
});
