# Bluff Professor

A daily 60-second fact-bluff game starring a custom Three.js professor. Players decide whether ten claims are legitimate or nonsense, with a theatrical professor reacting to their decisions.

## Run locally

With Node.js installed, from this folder run:

```powershell
npx serve .
```

Open the local URL printed by the command. Do not open `index.html` directly as a `file://` URL because the game loads `claims.json` and the voice manifest with `fetch()`.

## Professor voice

The game now uses **pre-rendered audio files**. It does not load Kokoro, ONNX Runtime, WebGPU, WebAssembly inference, or Hugging Face assets in the browser. This prevents live speech generation from consuming browser resources or freezing gameplay.

To audition the four British male Kokoro presets and generate the audio library, follow [VOICE_PROVIDER.md](VOICE_PROVIDER.md). The short version:

```powershell
python tools/generate_voice.py --samples
python tools/generate_voice.py --all --voice bm_george --speed 0.94
```

George (`bm_george`) is the selected professor voice. The first command generates four local audition files. The second generates the complete dialogue and claim library in George’s voice. Commit the generated `voice-assets/` directory with the site files.

If no voice pack has been generated yet, the game uses the browser's speech synthesis as a temporary fallback. Once `voice-assets/manifest.json` is marked ready, the game plays only the saved audio clips.

## Deploy to Cloudflare Workers Static Assets

The Worker is now a simple static-assets pass-through. There is no model proxy and no runtime model dependency. Keep the static asset directory at `.` and deploy from the repository root:

```powershell
npm test
npx wrangler deploy
```

Make sure the generated `voice-assets/` directory is committed before deploying if you want the pre-rendered professor voice live.

## Tests

```powershell
npm test
```

Automated tests cover the daily schedule, scene initialisation, static voice integration, and Worker asset pass-through. They do not replace listening to the generated audition clips or testing playback on a real phone/browser.

## Project files

- `index.html` — game UI, Three.js professor, gameplay and audio playback
- `three.min.js` — Three.js runtime
- `claims.json` — claim data
- `tools/generate_voice.py` — one-time local Kokoro batch generator
- `voice-assets/` — generated audition and game audio (created by the generator)
- `voice-lab.html` — compares saved voice audition files
- `worker.js` / `wrangler.jsonc` — static asset deployment
- `CLAIMS_AUDIT.md` — claim review notes
- `CHANGELOG.md` — project changes


## George's Comedy Engine

The game now includes research-informed, original humour pools for Malawi campus life, premeds, medical school, general university life, group work, hostels, transport, data/connectivity, examinations, social events and Chichewa expressions. See `HUMOUR_RESEARCH.md` for source notes and editorial safeguards. The full audio build defaults to George (`bm_george`):

```powershell
python tools/generate_voice.py --all --voice bm_george --speed 0.94
```
