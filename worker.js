// Static-assets Worker only. Speech is pre-rendered and served as ordinary files.
// No model proxy, inference runtime, GPU, WASM, or third-party fetches are needed.
export default {
  async fetch(request, env) {
    return env.ASSETS.fetch(request);
  }
};
