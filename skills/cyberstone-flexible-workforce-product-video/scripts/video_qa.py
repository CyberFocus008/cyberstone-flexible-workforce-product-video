#!/usr/bin/env python3
"""Validate video specifications, audio coverage, black frames, and silence."""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any


def require_command(name: str) -> str:
    executable = shutil.which(name)
    if not executable:
        raise SystemExit(f"Required command not found: {name}")
    return executable


def fraction(value: str | None) -> float | None:
    if not value or value in {"0/0", "N/A"}:
        return None
    if "/" in value:
        numerator, denominator = value.split("/", 1)
        if float(denominator) == 0:
            return None
        return float(numerator) / float(denominator)
    return float(value)


def seconds(value: Any) -> float | None:
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return None
    return parsed if math.isfinite(parsed) else None


def probe(ffprobe: str, video: Path) -> dict[str, Any]:
    result = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "stream=index,codec_type,codec_name,width,height,avg_frame_rate,r_frame_rate,duration,sample_rate,channels",
            "-show_entries",
            "format=duration,size",
            "-of",
            "json",
            str(video),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(result.stdout)


def add_check(checks: list[dict[str, Any]], level: str, name: str, detail: str) -> None:
    checks.append({"level": level, "name": name, "detail": detail})


def deep_scan(ffmpeg: str, video: Path, checks: list[dict[str, Any]]) -> None:
    black = subprocess.run(
        [
            ffmpeg,
            "-hide_banner",
            "-i",
            str(video),
            "-vf",
            "blackdetect=d=0.5:pic_th=0.98",
            "-an",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    black_periods = re.findall(
        r"black_start:([0-9.]+) black_end:([0-9.]+) black_duration:([0-9.]+)", black.stderr
    )
    if black_periods:
        detail = ", ".join(f"{start}-{end}s ({duration}s)" for start, end, duration in black_periods)
        add_check(checks, "warn", "black-frames", detail)
    else:
        add_check(checks, "pass", "black-frames", "no black period >= 0.5s detected")

    silence = subprocess.run(
        [
            ffmpeg,
            "-hide_banner",
            "-i",
            str(video),
            "-af",
            "silencedetect=noise=-45dB:d=1.0",
            "-vn",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    silence_starts = re.findall(r"silence_start: ([0-9.]+)", silence.stderr)
    silence_ends = re.findall(r"silence_end: ([0-9.]+) \| silence_duration: ([0-9.]+)", silence.stderr)
    if silence_starts or silence_ends:
        detail = f"starts={silence_starts}, ends={silence_ends}"
        add_check(checks, "warn", "silence", detail)
    else:
        add_check(checks, "pass", "silence", "no silence period >= 1.0s detected")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--expected-duration", type=float)
    parser.add_argument("--duration-tolerance", type=float, default=0.25)
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument("--fps", type=float, default=25.0)
    parser.add_argument("--require-audio", action="store_true")
    parser.add_argument("--max-av-gap", type=float, default=0.8)
    parser.add_argument("--deep", action="store_true")
    parser.add_argument("--json-out", type=Path)
    args = parser.parse_args()

    video_path = args.video.expanduser().resolve()
    if not video_path.is_file():
        raise SystemExit(f"Video does not exist: {video_path}")
    ffprobe = require_command("ffprobe")
    info = probe(ffprobe, video_path)
    streams = info.get("streams", [])
    video = next((stream for stream in streams if stream.get("codec_type") == "video"), None)
    audio = next((stream for stream in streams if stream.get("codec_type") == "audio"), None)
    checks: list[dict[str, Any]] = []

    if not video:
        add_check(checks, "fail", "video-stream", "missing")
    else:
        add_check(checks, "pass", "video-stream", video.get("codec_name", "unknown"))
        actual_size = (video.get("width"), video.get("height"))
        expected_size = (args.width, args.height)
        add_check(
            checks,
            "pass" if actual_size == expected_size else "fail",
            "resolution",
            f"actual={actual_size[0]}x{actual_size[1]}, expected={expected_size[0]}x{expected_size[1]}",
        )
        actual_fps = fraction(video.get("avg_frame_rate") or video.get("r_frame_rate"))
        fps_ok = actual_fps is not None and abs(actual_fps - args.fps) <= 0.01
        add_check(
            checks,
            "pass" if fps_ok else "fail",
            "fps",
            f"actual={actual_fps}, expected={args.fps}",
        )

    format_duration = seconds(info.get("format", {}).get("duration"))
    if format_duration is None:
        add_check(checks, "fail", "duration", "missing")
    elif args.expected_duration is None:
        add_check(checks, "pass", "duration", f"{format_duration:.3f}s")
    else:
        duration_ok = abs(format_duration - args.expected_duration) <= args.duration_tolerance
        add_check(
            checks,
            "pass" if duration_ok else "fail",
            "duration",
            f"actual={format_duration:.3f}s, expected={args.expected_duration:.3f}s +/- {args.duration_tolerance:.3f}s",
        )

    if audio:
        add_check(
            checks,
            "pass",
            "audio-stream",
            f"{audio.get('codec_name', 'unknown')}, {audio.get('sample_rate', '?')}Hz, {audio.get('channels', '?')}ch",
        )
    else:
        add_check(checks, "fail" if args.require_audio else "warn", "audio-stream", "missing")

    if video and audio:
        video_duration = seconds(video.get("duration")) or format_duration
        audio_duration = seconds(audio.get("duration")) or format_duration
        if video_duration is not None and audio_duration is not None:
            gap = abs(video_duration - audio_duration)
            add_check(
                checks,
                "pass" if gap <= args.max_av_gap else "fail",
                "av-duration-gap",
                f"{gap:.3f}s (max {args.max_av_gap:.3f}s)",
            )

    if args.deep:
        ffmpeg = require_command("ffmpeg")
        deep_scan(ffmpeg, video_path, checks)

    status = "fail" if any(check["level"] == "fail" for check in checks) else "pass"
    report = {"file": video_path.name, "status": status, "checks": checks}
    for check in checks:
        print(f"[{check['level'].upper()}] {check['name']}: {check['detail']}")
    print(f"Video QA: {status.upper()}")

    if args.json_out:
        output = args.json_out.expanduser().resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 1 if status == "fail" else 0


if __name__ == "__main__":
    raise SystemExit(main())
