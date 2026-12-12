# Test report — George's Comedy Engine and pre-rendered voice build

## Automated checks

Run from the repository root:

```powershell
npm test
```

**Result: 12/12 automated tests passing** in the build environment.

Coverage includes:

- Daily-edition schedule, deterministic selection, category balance and historical stability.
- Three.js scene initialisation and mobile GPU variable scope.
- Worker static-asset pass-through.
- No Kokoro/ONNX/WebGPU/WASM inference in the browser game or voice studio.
- Static audio manifest loading and audio-element playback.
- Four British male audition presets and CPU-only batch generator configuration.
- George selected as the default full-game voice.
- Twelve themed comedy pools, premed terminology, contextual joke insertion and research notes.
- Safe initial manifest state before the full audio pack has been generated.

## Voice pack status

The developer has successfully installed Kokoro and generated the four local audition samples. George was selected by the developer. This source package contains the updated dialogue and generator, but does not contain the developer's locally generated audition WAVs or the full game audio pack. Run the command in `VOICE_PROVIDER.md` on the developer's machine to create the full pack.

The generator currently identifies **323 unique clips**: 236 dialogue strings, 80 claim statements and 7 dynamic tags.

## Not yet verified

- The full 323-clip George batch has not yet been rendered in this build.
- Actual pronunciation of the Chichewa phrases needs review by a fluent Malawian speaker.
- Full browser/device playback and a fresh mobile performance trace have not been run as part of this comedy update.
