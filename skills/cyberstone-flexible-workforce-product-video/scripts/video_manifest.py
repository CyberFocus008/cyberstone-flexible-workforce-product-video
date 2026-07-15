#!/usr/bin/env python3
"""Create a privacy-safe Markdown inventory for delivered video files."""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
from pathlib import Path
from typing import Any


VIDEO_SUFFIXES = {".mp4", ".mov", ".m4v", ".webm"}


def require_ffprobe() -> str:
    executable = shutil.which("ffprobe")
    if not executable:
        raise SystemExit("Required command not found: ffprobe")
    return executable


def probe_video(ffprobe: str, path: Path) -> dict[str, Any]:
    result = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "stream=index,codec_type,codec_name,width,height,avg_frame_rate,r_frame_rate,duration",
            "-show_entries",
            "format=duration,size",
            "-of",
            "json",
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(result.stdout)


def parse_float(raw: Any) -> float | None:
    try:
        parsed = float(raw)
    except (TypeError, ValueError):
        return None
    return parsed if math.isfinite(parsed) else None


def parse_fps(raw: str | None) -> float | None:
    if not raw or raw in {"N/A", "0/0"}:
        return None
    if "/" in raw:
        numerator, denominator = raw.split("/", 1)
        if float(denominator) == 0:
            return None
        return float(numerator) / float(denominator)
    return float(raw)


def fmt_duration(raw: Any) -> str:
    seconds = parse_float(raw)
    if seconds is None:
        return "-"
    if seconds >= 60:
        minutes = int(seconds // 60)
        return f"{minutes}:{seconds - minutes * 60:04.1f}"
    return f"{seconds:.1f}s"


def fmt_size(raw: Any) -> str:
    size = parse_float(raw)
    return "-" if size is None else f"{size / 1024 / 1024:.1f} MB"


def safe_cell(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def video_row(ffprobe: str, root: Path, path: Path) -> str:
    rel = safe_cell(path.relative_to(root))
    try:
        info = probe_video(ffprobe, path)
    except (subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        detail = getattr(exc, "stderr", "") or str(exc)
        detail = safe_cell(detail.strip().splitlines()[0] if detail.strip() else "probe failed")
        return f"| `{rel}` | ERROR | - | - | - | - | {detail} |"

    streams = info.get("streams", [])
    video = next((stream for stream in streams if stream.get("codec_type") == "video"), {})
    audio = next((stream for stream in streams if stream.get("codec_type") == "audio"), {})
    fmt = info.get("format", {})
    resolution = "-"
    if video.get("width") and video.get("height"):
        resolution = f"{video['width']}x{video['height']}"
    fps = parse_fps(video.get("avg_frame_rate") or video.get("r_frame_rate"))
    fps_text = "-" if fps is None else f"{fps:.3f}".rstrip("0").rstrip(".")
    codecs = video.get("codec_name", "-")
    if audio:
        codecs = f"{codecs} + {audio.get('codec_name', '-')}"

    video_duration = parse_float(video.get("duration"))
    audio_duration = parse_float(audio.get("duration"))
    gap = "-"
    if video_duration is not None and audio_duration is not None:
        gap = f"{abs(video_duration - audio_duration):.3f}s"

    return (
        f"| `{rel}` | {fmt_duration(fmt.get('duration'))} | {resolution} | {fps_text} | "
        f"{codecs} | {fmt_size(fmt.get('size'))} | {gap} |"
    )


def build_manifest(ffprobe: str, root: Path, show_root: bool) -> str:
    videos = sorted(
        path for path in root.rglob("*") if path.is_file() and path.suffix.lower() in VIDEO_SUFFIXES
    )
    lines = ["# Video Manifest", ""]
    lines.append(f"Root: `{safe_cell(root) if show_root else '.'}`")
    lines.extend(
        [
            "",
            "| File | Duration | Resolution | FPS | Codecs | Size | A/V gap |",
            "|---|---:|---|---:|---|---:|---:|",
        ]
    )
    if videos:
        lines.extend(video_row(ffprobe, root, video) for video in videos)
    else:
        lines.append("| _No video files found_ | - | - | - | - | - | - |")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Folder to scan recursively")
    parser.add_argument("--out", type=Path, help="Markdown output path")
    parser.add_argument("--show-root", action="store_true", help="Include the absolute root path")
    args = parser.parse_args()

    root = args.root.expanduser().resolve()
    if not root.is_dir():
        raise SystemExit(f"Folder does not exist or is not a directory: {root}")
    ffprobe = require_ffprobe()
    manifest = build_manifest(ffprobe, root, args.show_root)
    if args.out:
        output = args.out.expanduser().resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(manifest, encoding="utf-8")
    else:
        print(manifest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
