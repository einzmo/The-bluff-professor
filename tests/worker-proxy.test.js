import test from 'node:test';
import assert from 'node:assert/strict';
import worker from '../worker.js';

test('Worker serves static assets without contacting external model hosts', async () => {
  let received = null;
  const request = new Request('https://game.example/voice-assets/manifest.json');
  const response = await worker.fetch(request, { ASSETS: { fetch: async req => { received = req; return new Response('{"ready":true}'); } } });
  assert.equal(received, request);
  assert.equal(response.status, 200);
  assert.match(await response.text(), /ready/);
});
