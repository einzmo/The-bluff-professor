# Bluff Professor

A daily 60-second fact-bluff game starring a custom Three.js professor. Players decide whether ten claims are legitimate or nonsense, with a theatrical professor reacting to their decisions.

## Run locally

This is a static browser game. No API key, database, or Node server is required.

With Node.js installed, from this folder run:

```powershell
npx serve .
```

Open the local URL printed by the command. You can also use another static file server. Do not open `index.html` directly as a `file://` URL because the game loads `claims.json` with `fetch()`.

## Neural voice

The game uses Kokoro-82M via `kokoro-js` in the browser. Open `voice-lab.html` to audition the four British male presets and save your preferred voice. See [VOICE_PROVIDER.md](VOICE_PROVIDER.md) for model loading, browser support, fallback behaviour, and limitations.

- Default voice: `bm_george` (British male)
- Other British male presets: `bm_fable`, `bm_daniel`, `bm_lewis`
- WebGPU first, WebAssembly fallback
- First use downloads the model; subsequent visits may use the browser cache
- No ElevenLabs API key or backend required

## Deploy to Cloudflare Workers Static Assets

The existing static-assets Worker deployment is suitable. The Worker serves the game files; neural speech inference runs in each player's browser.

The public runtime files are:

- `index.html`
- `claims.json`
- `three.min.js`

Use the existing Wrangler configuration and deployment workflow. The `npx wrangler deploy` command deploys the static-assets Worker. The model itself is downloaded from the public model/CDN endpoints when needed and is not bundled into the Worker.

The `.assetsignore` file excludes development notes, tests, and scripts from the public asset upload. Keep it in the repository.

## Tests

```powershell
npm test
```

The automated tests cover the daily schedule and static neural-voice integration checks. They do not replace testing speech playback on real browsers/devices.

## Project files

- `index.html` — game UI, Three.js professor, gameplay, audio and voice adapters
- `three.min.js` — Three.js runtime
- `claims.json` — claim data
- `generate_claims.py` — claim authoring utility (development only)
- `tests/` — automated checks
- `VOICE_PROVIDER.md` — neural voice technical notes
- `CLAIMS_AUDIT.md` — claim review notes
- `CHANGELOG.md` — project changes
