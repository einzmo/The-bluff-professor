#!/usr/bin/env python3
"""Generate pre-rendered Bluff Professor speech with Kokoro on the build machine.

The game itself never imports or runs Kokoro. This script runs once offline from
browser gameplay, then writes small audio files and a manifest into voice-assets/.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "voice-assets"
SAMPLE_TEXT = (
    "Good afternoon, ladies and gentlemen. Do settle yourselves. "
    "I am Professor Bluff, and this is not a lecture for the faint-hearted. "
    "Today, we shall separate the genuinely remarkable from the confidently ridiculous. "
    "I expect curiosity, a little courage, and absolutely no excuses. "
    "If you have not done the reading, do not worry. It will become painfully obvious "
    "in the next sixty seconds. Now, pay attention. I shall only explain this once."
)
VOICES = ("bm_george", "bm_fable", "bm_daniel", "bm_lewis")
DYNAMIC_TAGS = [
    "I shall have to revise my opinion of you.",
    "Do not make a habit of being competent.",
    "I am considering a standing ovation.",
    "I have marked your paper with a single, enormous question mark.",
    "The textbook has asked not to be associated with you.",
    "Even the chalk is disappointed.",
    "Voice restored. Do try to keep up.",
]


def parse_lines(index_html: str) -> list[str]:
    block_match = re.search(r"const B = \{([\s\S]*?)\n  \};", index_html)
    if not block_match:
        raise RuntimeError("Could not find the professor's Lines library in index.html")
    block = block_match.group(1)
    pattern = re.compile(r"([A-Za-z][A-Za-z0-9]*):\s*\[((?:\s*\"(?:\\.|[^\"\\])*\"\s*,?)+)\s*\]", re.S)
    lines: list[str] = []
    for match in pattern.finditer(block):
        raw = match.group(2).strip().rstrip(",")
        try:
            values = json.loads("[" + raw + "]")
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"Could not parse line group {match.group(1)}: {exc}") from exc
        lines.extend(x.strip() for x in values if isinstance(x, str) and x.strip())
    if not lines:
        raise RuntimeError("No dialogue lines were extracted from the Lines library")
    return lines


def collect_texts() -> list[str]:
    claims = json.loads((ROOT / "claims.json").read_text(encoding="utf-8"))
    index_html = (ROOT / "index.html").read_text(encoding="utf-8")
    lines = parse_lines(index_html)
    texts = list(lines) + DYNAMIC_TAGS + [str(c["t"]).strip() for c in claims]
    # Preserve order while removing duplicates.
    return list(dict.fromkeys(t for t in texts if t))


def init_pipeline():
    try:
        import torch
        from kokoro import KPipeline
    except ImportError as exc:
        raise RuntimeError(
            "Kokoro is not installed. Run: python -m pip install 'kokoro>=0.9.2' soundfile"
        ) from exc
    try:
        torch.set_num_threads(max(1, min(4, os.cpu_count() or 2)))
    except Exception:
        pass
    # Force CPU: generation is a one-time build task, never a browser workload.
    return KPipeline(lang_code="b", device="cpu")


def synthesize(pipeline, text: str, voice: str, speed: float):
    import numpy as np
    chunks = []
    for _graphemes, _phonemes, audio in pipeline(text, voice=voice, speed=speed, split_pattern=r"\n+"):
        if audio is None:
            continue
        if hasattr(audio, 'detach'):
            audio = audio.detach().cpu().numpy()
        arr = np.asarray(audio, dtype=np.float32).reshape(-1)
        if arr.size:
            chunks.append(arr)
    if not chunks:
        raise RuntimeError(f"Kokoro produced no audio for: {text[:80]!r}")
    return np.concatenate(chunks)


def save_audio(samples, output_base: Path) -> tuple[str, float]:
    import soundfile as sf
    import numpy as np
    output_base.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = shutil.which("ffmpeg")
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        temp_wav = Path(tmp.name)
    try:
        sf.write(str(temp_wav), np.asarray(samples, dtype=np.float32), 24000, subtype="PCM_16")
        duration = len(samples) / 24000.0
        if ffmpeg:
            target = output_base.with_suffix(".mp3")
            cmd = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", str(temp_wav),
                   "-ac", "1", "-ar", "24000", "-codec:a", "libmp3lame", "-b:a", "64k", str(target)]
            subprocess.run(cmd, check=True)
            return target.as_posix().replace(ROOT.as_posix() + "/", ""), duration
        target = output_base.with_suffix(".wav")
        shutil.copy2(temp_wav, target)
        return target.as_posix().replace(ROOT.as_posix() + "/", ""), duration
    finally:
        temp_wav.unlink(missing_ok=True)


def generate_samples(voice_filter: str | None, speed: float) -> None:
    pipeline = init_pipeline()
    voices = [voice_filter] if voice_filter else list(VOICES)
    out = ASSETS / "auditions"
    out.mkdir(parents=True, exist_ok=True)
    index = {"sample_text": SAMPLE_TEXT, "voices": {}}
    for voice in voices:
        print(f"\nGenerating audition: {voice} (CPU)…", flush=True)
        audio = synthesize(pipeline, SAMPLE_TEXT, voice, speed)
        rel, duration = save_audio(audio, out / voice)
        index["voices"][voice] = {"src": "./" + rel.replace("\\", "/"), "duration": round(duration, 3)}
        print(f"Saved {rel} · {duration:.1f}s", flush=True)
    (out / "manifest.json").write_text(json.dumps(index, indent=2), encoding="utf-8")
    print(f"\nAuditions ready in {out}. Open voice-lab.html to compare them.")


def generate_all(voice: str, speed: float, force: bool) -> None:
    import soundfile  # noqa: F401
    texts = collect_texts()
    pipeline = init_pipeline()
    clips: dict[str, dict[str, object]] = {}
    manifest_path = ASSETS / "manifest.json"
    existing = {}
    if manifest_path.exists() and not force:
        try:
            old = json.loads(manifest_path.read_text(encoding="utf-8"))
            if old.get("voice") == voice and old.get("ready"):
                existing = old.get("clips", {})
        except Exception:
            existing = {}
    print(f"Generating {len(texts)} unique dialogue/claim clips with {voice} on CPU…", flush=True)
    for idx, text in enumerate(texts, 1):
        if text in existing:
            old_clip = existing[text]
            old_path = ROOT / str(old_clip.get("src", ""))
            if old_path.is_file():
                clips[text] = old_clip
                continue
        digest = hashlib.sha256((voice + "\0" + text).encode("utf-8")).hexdigest()[:20]
        audio = synthesize(pipeline, text, voice, speed)
        rel, duration = save_audio(audio, ASSETS / "clips" / digest)
        clips[text] = {"src": "./" + rel.replace("\\", "/"), "duration": round(duration, 3)}
        print(f"[{idx:03d}/{len(texts):03d}] {duration:5.1f}s  {text[:72]}", flush=True)
    manifest = {
        "version": 1,
        "ready": True,
        "provider": "Kokoro-82M",
        "voice": voice,
        "language": "British English",
        "sample_rate": 24000,
        "format": "mp3" if shutil.which("ffmpeg") else "wav",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "clip_count": len(clips),
        "clips": clips,
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    total_bytes = sum((ROOT / clip["src"].removeprefix("./")).stat().st_size for clip in clips.values())
    print(f"\nDone. {len(clips)} clips · {total_bytes / (1024 * 1024):.1f} MB · voice {voice}")
    print("The game now plays these files directly. Commit voice-assets/ with the site files.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Bluff Professor's pre-rendered speech pack.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--samples", action="store_true", help="Generate four British male voice auditions.")
    mode.add_argument("--all", action="store_true", help="Generate all game dialogue and claim audio.")
    parser.add_argument("--voice", choices=VOICES, help="Voice for samples or full export (default: all four samples / bm_george for --all).")
    parser.add_argument("--speed", type=float, default=0.94, help="Speech speed (default 0.94).")
    parser.add_argument("--force", action="store_true", help="Regenerate clips even if already present.")
    args = parser.parse_args()
    if not 0.75 <= args.speed <= 1.15:
        parser.error("--speed must be between 0.75 and 1.15")
    try:
        if args.samples:
            generate_samples(args.voice, args.speed)
        else:
            generate_all(args.voice or "bm_george", args.speed, args.force)
    except Exception as exc:
        print(f"\nVOICE BUILD FAILED: {exc}", file=sys.stderr)
        print("Check the setup notes in VOICE_PROVIDER.md. No game files were changed.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
