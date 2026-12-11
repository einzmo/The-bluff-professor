# Voice provider integration

The game now routes professor speech through a small provider adapter (`VoiceProviders`) rather than calling a single provider throughout gameplay. The included provider is the browser's built-in speech synthesis, with a procedural audio fallback when speech synthesis is unavailable. It prefers British English voices when the device exposes them, but voice quality and accent are controlled by the browser/operating system.

## Adapter contract

A custom provider can be installed before the main game script by defining `window.BluffProfessorVoiceProvider`:

```js
window.BluffProfessorVoiceProvider = {
  available() {
    return true; // Return a synchronous boolean.
  },
  speak(text, options) {
    // Start playback and return an estimated duration in seconds.
    // options contains pitch and rate hints.
    return Math.max(1, text.length * 0.06);
  },
  cancel() {
    // Stop any current speech/audio.
  },
  get active() {
    // True while the custom provider is speaking.
    return false;
  },
  mouth() {
    // Optional 0..1 mouth-open value for character lip movement.
    return 0;
  }
};
```

The game registers this as the `custom` provider and selects it when available. The adapter can also be registered or selected through `window.__bp.VoiceProviders` after startup. If no custom adapter is present, the browser provider remains selected.

## Neural TTS security

A premium neural voice provider has **not** been activated in this build because the project has no voice-provider account, server endpoint, or API secret. Do not put a cloud TTS key in `index.html`, a client-side JavaScript file, or `claims.json`.

For production, implement a same-origin backend route such as `POST /api/voice`. Store the provider secret in the server's environment variables. The browser adapter should send only the text and voice settings to that route, receive audio bytes, play them, and implement `cancel()`, `active`, and optionally `mouth()`. The backend should enforce text length limits, rate limits, authentication/abuse controls, and provider error handling. Keep the existing browser provider as a fallback if the server or provider is unavailable.

The `VoiceProviders` interface is the seam for that integration; the current game does not claim that a neural provider is already connected.
