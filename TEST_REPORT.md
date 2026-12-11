# Test report

## Passed

- JavaScript syntax check (`node --check`) on the inline game script.
- Daily schedule test: eight editions partition all 80 claims without repeats; each edition contains ten claims; no category contributes more than two claims to a daily set; every daily set contains at least two easy, two medium, and two hard claims; repeated day numbers are deterministic.
- Historical schedule test: appending a future ten-claim pool version leaves the first eight editions unchanged; the new batch is served before the expanded pool cycles.
- UTC launch boundary test: 11 December 2026 remains pre-launch; edition 1 opens at 00:00 UTC on 12 December 2026.
- Claims JSON validation: 80 sequential unique IDs, 80 unique claim texts, 80 HTTPS source references, category labels, difficulty values, and explanations.
- Python syntax compilation for `generate_claims.py`.
- Local HTTP delivery checks returned successfully for `index.html`, `claims.json`, and `three.min.js`.

## Not completed in this environment

- Full interactive browser testing and screenshots at mobile/desktop viewport sizes. A headless Chromium attempt did not produce a screenshot before timeout, so I am not claiming a visual browser pass.
- Physical-device checks for iOS Safari and Android Chrome.
- Live neural TTS integration and testing; this requires a server endpoint and provider credentials.
- Cross-device score sync, global leaderboard, and live multiplayer; these require a backend and are not represented as working features.

The code-level tests passed, but the game should receive a real browser and device QA pass before public deployment.
