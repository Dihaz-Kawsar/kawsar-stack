#!/usr/bin/env python3
"""Deterministic media verification for /ks-code2vid: caption timing, ffprobe codec/AV sync, and keyframe extraction."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path


def check_captions(path: Path, max_duration: float | None) -> list[str]:
    issues: list[str] = []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"Captions JSON unreadable: {exc}"]

    items = data if isinstance(data, list) else data.get("captions") or data.get("lines") or data.get("beats")
    if not isinstance(items, list) or not items:
        return ["Captions JSON has 0 entries (empty captions are banned)"]

    prev_end = 0.0
    for idx, it in enumerate(items, 1):
        if not isinstance(it, dict):
            issues.append(f"Caption #{idx}: expected object")
            continue
        text = str(it.get("text") or it.get("display") or "").strip()
        start = it.get("start")
        end = it.get("end")
        if not text:
            issues.append(f"Caption #{idx}: empty text")
        if not isinstance(start, (int, float)) or not isinstance(end, (int, float)):
            issues.append(f"Caption #{idx}: numeric start/end required")
            continue
        if start < 0 or end <= start:
            issues.append(f"Caption #{idx}: invalid range [{start}, {end}]")
        if start < prev_end - 0.01:
            issues.append(f"Caption #{idx}: overlaps previous caption ({start} < {prev_end})")
        if max_duration is not None and end > max_duration + 0.5:
            issues.append(f"Caption #{idx}: exceeds duration budget ({end}s > {max_duration}s)")
        prev_end = max(prev_end, float(end))
    return issues


def check_video(video: Path, frames_dir: Path | None, max_drift: float) -> tuple[list[str], dict[str, object]]:
    issues: list[str] = []
    meta: dict[str, object] = {}
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return ["ffprobe not found in PATH; install ffmpeg to verify rendered video"], meta

    proc = subprocess.run(
        [ffprobe, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(video)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
    )
    if proc.returncode != 0:
        return [f"ffprobe failed: {proc.stderr.strip()}"], meta

    info = json.loads(proc.stdout)
    streams = info.get("streams", [])
    vstreams = [s for s in streams if s.get("codec_type") == "video"]
    astreams = [s for s in streams if s.get("codec_type") == "audio"]
    if not vstreams:
        return ["No video stream found"], meta

    vs = vstreams[0]
    pix_fmt = vs.get("pix_fmt", "")
    v_dur = float(vs.get("duration") or info.get("format", {}).get("duration") or 0.0)
    meta = {
        "width": vs.get("width"),
        "height": vs.get("height"),
        "pix_fmt": pix_fmt,
        "fps": vs.get("r_frame_rate"),
        "video_duration_s": round(v_dur, 3),
        "has_audio": bool(astreams),
    }

    if pix_fmt and pix_fmt != "yuv420p":
        issues.append(f"Non-universal pixel format '{pix_fmt}' (expected yuv420p for cross-player playback)")
    if v_dur <= 0:
        issues.append("Video duration is 0s")

    if astreams:
        a_dur = float(astreams[0].get("duration") or 0.0)
        meta["audio_duration_s"] = round(a_dur, 3)
        if a_dur > 0 and abs(v_dur - a_dur) > max_drift:
            issues.append(f"A/V duration drift {abs(v_dur - a_dur):.3f}s exceeds {max_drift}s")

    ffmpeg = shutil.which("ffmpeg")
    if frames_dir and ffmpeg and v_dur > 0:
        frames_dir.mkdir(parents=True, exist_ok=True)
        extracted: list[str] = []
        for pct in (0.10, 0.35, 0.65, 0.90):
            ts = max(0.0, v_dur * pct)
            out_png = frames_dir / f"keyframe_{int(pct * 100):02d}pct.png"
            fp = subprocess.run(
                [ffmpeg, "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(video), "-frames:v", "1", str(out_png)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=30,
            )
            if fp.returncode == 0 and out_png.is_file() and out_png.stat().st_size > 0:
                extracted.append(str(out_png))
            else:
                issues.append(f"Failed to extract keyframe at {ts:.2f}s")
        meta["keyframes"] = extracted

    return issues, meta


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify /ks-code2vid captions, ffprobe streams, A/V sync, and keyframes.")
    ap.add_argument("--video", help="Rendered video file (e.g. out.mp4)")
    ap.add_argument("--captions", help="Captions/beats JSON file")
    ap.add_argument("--extract-keyframes", help="Directory to write 10%%/35%%/65%%/90%% verification PNGs")
    ap.add_argument("--max-duration", type=float, help="Optional maximum duration budget in seconds")
    ap.add_argument("--max-drift", type=float, default=0.15, help="Max allowed A/V duration drift in seconds (default 0.15)")
    ap.add_argument("--probe-toolchain", action="store_true", help="Report available video/audio/browser binaries")
    args = ap.parse_args()

    if args.probe_toolchain:
        tools = ["ffmpeg", "ffprobe", "node", "npx", "manim", "chromium", "google-chrome", "playwright"]
        found = {t: shutil.which(t) for t in tools}
        print(json.dumps({"toolchain": found}, indent=2))
        return 0

    issues: list[str] = []
    report: dict[str, object] = {}

    if args.captions:
        cpath = Path(args.captions).resolve()
        if not cpath.is_file():
            issues.append(f"Captions file not found: {args.captions}")
        else:
            issues.extend(check_captions(cpath, args.max_duration))
            report["captions"] = str(cpath)

    if args.video:
        vpath = Path(args.video).resolve()
        if not vpath.is_file():
            issues.append(f"Video file not found: {args.video}")
        else:
            frames_dir = Path(args.extract_keyframes).resolve() if args.extract_keyframes else None
            v_issues, meta = check_video(vpath, frames_dir, args.max_drift)
            issues.extend(v_issues)
            report["video"] = meta

    if not args.captions and not args.video:
        ap.print_help()
        return 0

    report["status"] = "PASS" if not issues else "FAIL"
    report["issues"] = issues
    print(json.dumps(report, indent=2))
    return 0 if not issues else 1


if __name__ == "__main__":
    raise SystemExit(main())
