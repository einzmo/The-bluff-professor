# Bluff Professor — Premium Build

A mobile-first, single-page fact-bluff game. The original Three.js professor, lecture-hall scene, procedural sound engine, and swipe-first interaction model have been retained and extended.

## Run locally

Serve the folder over HTTP (do not open `index.html` as a `file://` URL):

```bash
python -m http.server 8000
```

Then open `http://localhost:8000`.

No build step or npm installation is required for the game itself. `three.min.js` is bundled locally.

## Controls

- Swipe right or tap **LEGIT** for a true claim.
- Swipe left or tap **NONSENSE** for a false claim.
- Every lecture has ten claims and a 60-second countdown.
- The three top-right controls independently toggle professor voice, music, and sound effects.
- Voice uses the device's available English speech-synthesis voice, preferring British voices where the browser exposes them. If speech synthesis is unavailable, the original procedural vocal sound remains as a fallback. The quality and accent depend on the user's device/browser; this is not a cloud neural voice.
- The game respects reduced-motion preferences and includes tap controls as an alternative to swiping.

## Daily editions and challenge links

Daily editions use UTC dates so players in different time zones receive the same edition. Each edition is deterministic. The current first pool contains 80 claims: the first eight daily editions partition all 80 claims without repeating a claim. Each edition is category- and difficulty-balanced: the current schedule keeps any one category to at most two claims and includes at least two claims at each difficulty level. Once the pool is exhausted, a new deterministic shuffle begins.

Challenge links use `#challenge=<edition-day-number>` and reproduce the exact ten claims for that edition. They do not require a server.

### Adding more daily claims without changing old editions

The daily schedule is versioned in `index.html` in `DAILY_POOL_VERSIONS`.

When a new verified batch of ten claims is appended to `claims.json`, add a new version. For example, after the current 80-claim pool has completed its first eight editions:

```js
{ startDay: 8, poolSize: 90, previousPoolSize: 80, seed: 0xA17E2026 }
```

For each later version, `startDay` is the next unused UTC edition day, `poolSize` is the cumulative number of claims in the pool, and `previousPoolSize` is the prior cumulative pool size. The first day of a new version serves only the newly added ten claims; subsequent editions reshuffle the expanded pool. This keeps previous editions reproducible and avoids repeats until the pool has been exhausted.

Keep the claim bank append-only. Do not reorder or edit the first 80 claim IDs, text, answers, or categories, and do not change the selection algorithm or seed constants, if historical daily editions must remain unchanged.

## Claim sources

Every claim in the current 80-claim bank has a source reference. After answering a claim, use its **Source** link to open the supporting reference. Some claims are nuanced summaries of research or historical evidence; the source notes are included in `CLAIMS_AUDIT.md`. Review wording and source availability again before a public commercial launch.

The included `generate_claims.py` is an optional Anthropic-powered claim-generation and web-verification helper. It requires an Anthropic API key and the `anthropic` Python package. It appends only claims whose proposed verdict matches a web-search verification and whose source URL is HTTPS. After generating a new batch, add the appropriate `DAILY_POOL_VERSIONS` entry as described above and regenerate `CLAIMS_AUDIT.md` so the source ledger stays in sync.

## Persistence and online features

- The official daily result is saved in browser `localStorage` on that device.
- Before the configured launch date (12 December 2026 UTC), the main button opens a practice preview rather than consuming the first official daily edition.
- Practice mode does not overwrite the official daily result.
- Challenge links reproduce a daily edition, but there is no server-side identity, cross-device score sync, global leaderboard, or live multiplayer. Those require a backend.

## Deployment

Upload the complete folder to any static web host (for example, GitHub Pages, Netlify, or Cloudflare Pages). Keep `index.html`, `three.min.js`, and `claims.json` together at the same path.

## Voice provider extension

The speech layer has a provider adapter interface. See `VOICE_PROVIDER.md` for the custom adapter contract and the secure server-side pattern for adding neural TTS. No neural TTS API key or cloud service is configured in this ZIP; the included browser voice and procedural fallback are functional.

The optional claim generator defaults to the current Anthropic Claude Sonnet 5 API model ID and can be overridden with `ANTHROPIC_MODEL`. The generator itself has been syntax-checked, but it has not been run against a live Anthropic account in this build.
