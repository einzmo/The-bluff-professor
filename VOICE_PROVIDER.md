# Professor voice: pre-rendered Kokoro audio

## Why this architecture

The game no longer runs a speech model in the browser. There is no `kokoro-js`, ONNX Runtime, WebGPU, WebAssembly inference, model download, or Hugging Face proxy in the player experience.

Kokoro is used only as a **one-time build tool** on a developer computer. It renders dialogue into small MP3 (or WAV) files. The deployed game fetches and plays those ordinary audio files with the browser's native audio element. This keeps inference out of the game and avoids the GPU/WASM path that previously stalled the browser.

## Step 1 — install the build-time voice engine

Use Python 3.10+ and install Kokoro and SoundFile:

```powershell
py -3 -m venv .voice-venv
.\.voice-venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install "kokoro>=0.9.2" soundfile
```

Kokoro's English pipeline uses Misaki for grapheme-to-phoneme conversion. Install eSpeak-NG as well so out-of-dictionary English words have a fallback, and make sure `espeak-ng` is on PATH. The official Kokoro instructions describe the same `KPipeline(lang_code='b')` setup for British English.

The first run downloads the Kokoro model and the voice embeddings to the local machine. This is a build-time download, not a game-player download. Generation is explicitly pinned to CPU and uses a small thread count; it does not require WebGPU or a CUDA GPU.

## Step 2 — generate audition samples

From the repository root:

```powershell
python tools/generate_voice.py --samples
```

This creates the same theatrical audition passage in four British male presets:

- `bm_george`
- `bm_fable`
- `bm_daniel`
- `bm_lewis`

Open `voice-lab.html` through a local static server or the deployed site. The studio plays these saved files; it does not synthesize anything in the browser. The chosen preset is stored as `bp_voice_choice` in that browser.

## Step 3 — generate the full game voice pack

George is the selected voice. Run this command for the complete game pack:

```powershell
python tools/generate_voice.py --all --voice bm_george --speed 0.94
```

The generator reads `claims.json` and the professor's dialogue arrays in `index.html`. It creates audio for all 80 claim statements, 236 unique dialogue strings (including the new comedy pools), the short streak punchlines, and the voice-restored line. The current build contains 323 unique clips in total. Claim presentation is spoken as two clips (claim, then professor intro), so the game does not need hundreds of pre-combined variants.

- If FFmpeg is installed, clips are encoded as mono 24 kHz MP3 at 64 kbps.
- If FFmpeg is unavailable, the generator keeps 24 kHz WAV files and writes the correct file paths into the manifest.
- Existing files are reused when the selected voice matches. Pass `--force` to regenerate everything.
- The generator writes `voice-assets/manifest.json` only after all requested clips have been rendered.

## Step 4 — deploy the assets

Commit the generated `voice-assets/` directory along with the site files and deploy normally:

```powershell
npm test
npx wrangler deploy
```

The public repository will contain only the generated speech files and manifest. The Python generator and developer notes are excluded from Cloudflare static assets by `.assetsignore`.

## Runtime behaviour

- Game playback uses a single reusable HTML audio element and loads clips only when needed.
- The initial audio queue waits for a user gesture if the browser blocks autoplay.
- The professor's mouth uses a lightweight speaking envelope while the clip plays; no audio model or analyser workload is required.
- If the manifest is not ready or a requested clip is missing, the game falls back to the browser's built-in speech synthesis so the game remains usable during setup.
- The voice toggle mutes both the pre-rendered voice and the fallback.

## Limitations

Kokoro provides preset voices, not a custom voice clone. The four British male presets are different timbres, not a guarantee of a particular actor-like performance. Listen to the four audition recordings before rendering the full library. The current runtime has no access to the user's computer, so actual voice choice and playback still need confirmation after the audition files are generated locally. Chichewa phrase pronunciation should also be reviewed by a fluent speaker before public release.

## Model licence

Kokoro-82M model weights are published under Apache-2.0. Review the upstream model card and voice notes before redistribution: https://huggingface.co/hexgrad/Kokoro-82M
