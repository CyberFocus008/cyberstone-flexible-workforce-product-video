#!/usr/bin/env python3
"""Create an evenly sampled contact sheet from a video with ffmpeg."""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
from pathlib import Path


def require_command(name: str) -> str:
    executable = shutil.which(name)
    if not executable:
        raise SystemExit(f"Required command not found: {name}")
    return executable


def probe_duration(ffprobe: str, video: Path) -> float:
    result = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "json",
            str(video),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    duration = float(json.loads(result.stdout)["format"]["duration"])
    if duration <= 0:
        raise SystemExit("Video duration must be greater than zero")
    return duration


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--count", type=int, default=12, help="Number of sampled frames")
    parser.add_argument("--columns", type=int, default=4)
    parser.add_argument("--width", type=int, default=480, help="Width of each tile")
    args = parser.parse_args()

    video = args.video.expanduser().resolve()
    output = args.out.expanduser().resolve()
    if not video.is_file():
        raise SystemExit(f"Video does not exist: {video}")
    if not 4 <= args.count <= 24:
        raise SystemExit("--count must be between 4 and 24")
    if args.columns < 1 or args.columns > args.count:
        raise SystemExit("--columns must be between 1 and --count")

    ffmpeg = require_command("ffmpeg")
    ffprobe = require_command("ffprobe")
    duration = probe_duration(ffprobe, video)
    rows = math.ceil(args.count / args.columns)
    sample_rate = args.count / duration
    output.parent.mkdir(parents=True, exist_ok=True)

    filters = (
        f"fps={sample_rate:.10f},"
        f"scale={args.width}:-2:flags=lanczos,"
        f"tile={args.columns}x{rows}:nb_frames={args.count}:padding=8:margin=8:color=white"
    )
    command = [
        ffmpeg,
        "-y",
        "-v",
        "error",
        "-i",
        str(video),
        "-vf",
        filters,
        "-frames:v",
        "1",
        "-q:v",
        "2",
        str(output),
    ]
    subprocess.run(command, check=True)
    print(f"Contact sheet: {output}")
    print(f"Frames: {args.count}, layout: {args.columns}x{rows}, duration: {duration:.3f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
