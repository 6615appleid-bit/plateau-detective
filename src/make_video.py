#!/usr/bin/env python3
"""Assemble the 30s silent captioned demo video from rendered scenes.

Scenes come from make_screenshots.py (assets/video-scenes/), real
headless-Chromium renders of the direction-B pages. Slow push-in per scene,
crossfades, burned-in captions. Demo data only; re-shoot as a real
screen recording after deployment (docs/DEMO_SCRIPT.md).
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCENES = ROOT / "assets" / "video-scenes"
OUT = ROOT / "assets" / "demo-video-draft.mp4"
FONT = "/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf"

# (scene file, seconds, caption) — durations minus 3x0.8s crossfades = 30s
PLAN = [
    ("scene-1-overview.png", 8.5,
     "Three lifts have stopped moving"),
    ("scene-2-detail.png", 9.5,
     "The evidence, the likely cause, one change"),
    ("scene-3-empty.png", 6.5,
     "New account? It says so, plainly"),
    ("scene-4-limits.png", 7.9,
     "Sleep, food, pain: not in the log, not guessed"),
]
FADE = 0.8
FPS = 30


def main() -> None:
    for name, _, _ in PLAN:
        if not (SCENES / name).exists():
            sys.exit(f"Missing {SCENES / name}; run make_screenshots.py first")
    inputs, filters = [], []
    for i, (name, dur, caption) in enumerate(PLAN):
        inputs += ["-loop", "1", "-t", str(dur), "-i", str(SCENES / name)]
        frames = int(dur * FPS)
        cap = caption.replace("'", "\\'").replace(":", "\\:")
        # Slow push-in via animated crop on an oversized scale (much
        # faster than zoompan, which resamples every frame).
        filters.append(
            f"[{i}:v]scale=2016:1134:flags=lanczos,fps={FPS},"
            f"crop=1920:1080:x='48*n/{frames}':y='27*n/{frames}',"
            f"drawtext=fontfile={FONT}:text='{cap}':fontsize=30:"
            f"fontcolor=white:box=1:boxcolor=0x1D1D1F@0.82:boxborderw=14:"
            f"x=(w-text_w)/2:y=h-84,format=yuv420p[v{i}]")
    # chain crossfades
    offset = 0.0
    prev = "v0"
    for i in range(1, len(PLAN)):
        offset += PLAN[i - 1][1] - FADE
        label = f"x{i}" if i < len(PLAN) - 1 else "vout"
        filters.append(
            f"[{prev}][v{i}]xfade=transition=fade:duration={FADE}:"
            f"offset={offset:.2f}[{label}]")
        prev = label
    cmd = ["ffmpeg", "-y", *inputs,
           "-filter_complex", ";".join(filters),
           "-map", "[vout]", "-c:v", "libx264", "-preset", "veryfast",
           "-crf", "19", "-r", str(FPS), "-movflags", "+faststart",
           str(OUT)]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size", "-show_entries", "stream=width,height",
         "-of", "default=noprint_wrappers=1", str(OUT)],
        check=True, capture_output=True, text=True)
    print(probe.stdout.strip())
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
