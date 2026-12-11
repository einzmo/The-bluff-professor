# Change log

## Premium transformation build

- Preserved the original custom Three.js professor, lecture-hall scene, procedural animation, and audio engine.
- Added distinct professor performances for waiting, disappointment, laughter, sarcasm, and the final verdict; added an impatient idle beat during unanswered claims.
- Improved stage lighting, dark-academia palette, typography, claim-card treatment, dialogue bubble, buttons, result screen, and responsive mobile spacing.
- Added an intelligible speech layer that prefers British English voices where available, with an independent professor-voice toggle and the original procedural voice fallback.
- Added a voice-provider adapter seam so a server-backed neural TTS provider can be integrated without changing gameplay code. No neural provider or API key is configured.
- Split professor voice, music, and sound effects into independent controls.
- Added a real 60-second countdown, animated time bar, final-ten-second warning, and timeout result handling.
- Added deterministic UTC daily editions, category- and difficulty-balanced claim selection, eight non-repeating editions in the initial 80-claim pool, versioned future pool expansion, and reproducible challenge links.
- Added pre-launch preview handling so the official first edition does not get consumed before 12 December 2026 UTC.
- Expanded the fact bank from 40 to 80 unique claims, with source references, category labels, and difficulty values on all 80.
- Added claim source links to the answer explanation.
- Added a branded PNG result card, native file sharing where supported, download fallback, and copyable challenge links.
- Improved swipe cancellation handling so a cancelled pointer gesture cannot accidentally submit an answer.
- Updated the optional fact-generation script to validate verdict types, keep HTTPS sources, write category/difficulty metadata, and use the current configurable model default.
- Added README, voice-provider integration notes, claim-source audit, and automated daily-schedule test.
