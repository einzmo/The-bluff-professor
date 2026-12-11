import test from 'node:test';
import assert from 'node:assert/strict';
import worker from '../worker.js';

test('model proxy rewrites to Hugging Face and adds readable CORS headers', async () => {
  const originalFetch = globalThis.fetch;
  let requested = '';
  globalThis.fetch = async (url, init) => {
    requested = String(url);
    assert.equal(init.method, 'GET');
    return new Response('{"model_type":"style_text_to_speech_2"}', {
      status: 200,
      headers: { 'content-type': 'application/json' }
    });
  };
  try {
    const request = new Request('https://game.example/hf/onnx-community/Kokoro-82M-ONNX/resolve/main/config.json');
    const response = await worker.fetch(request, { ASSETS: { fetch: () => new Response('asset') } });
    assert.equal(response.status, 200);
    assert.equal(requested, 'https://huggingface.co/onnx-community/Kokoro-82M-ONNX/resolve/main/config.json');
    assert.equal(response.headers.get('access-control-allow-origin'), 'https://game.example');
    assert.match(await response.text(), /style_text_to_speech_2/);
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test('model proxy refuses paths outside the one public Kokoro model', async () => {
  let called = false;
  const originalFetch = globalThis.fetch;
  globalThis.fetch = async () => { called = true; return new Response('unexpected'); };
  try {
    const response = await worker.fetch(
      new Request('https://game.example/hf/some-other/model/resolve/main/config.json'),
      { ASSETS: { fetch: () => new Response('asset') } }
    );
    assert.equal(response.status, 404);
    assert.equal(called, false);
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test('model proxy answers preflight requests without contacting Hugging Face', async () => {
  const response = await worker.fetch(
    new Request('https://game.example/hf/onnx-community/Kokoro-82M-ONNX/resolve/main/config.json', { method: 'OPTIONS' }),
    { ASSETS: { fetch: () => new Response('asset') } }
  );
  assert.equal(response.status, 204);
  assert.equal(response.headers.get('access-control-allow-origin'), 'https://game.example');
});
