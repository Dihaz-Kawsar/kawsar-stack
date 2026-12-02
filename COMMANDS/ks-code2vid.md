---
id: ks-code2vid
name: ks-code2vid
command: /ks-code2vid
description: Turn any repo, architecture, git diff, PR, or changelog into a storyboarded, caption-verified deterministic explainer video.
args: "[--source repo|diff|pr|changelog] [--engine auto|html|remotion|manim|ffmpeg] [--duration 45-60] [--render]"
core:
  - CORE/KS-SYSTEM.md
skills:
  - SKILLS/ks-storyboard-motion/SKILL.md
packs:
  - PACKS/video-motion/SKILL.md
ks_agent: AGENTS/ks-media-producer.md
rules:
  - RULES/common.md
scripts:
  - SCRIPTS/codemaps.py
  - SCRIPTS/media_verify.py
auto_detect_stack: false
---

# /ks-code2vid

Convert a repository, architecture, git diff, PR, or changelog into a deterministic, caption-verified explainer video.

## Steps
1. **Probe toolchain & ingest source:**
   - Run `ks-run media-verify --probe-toolchain` to check installed binaries (`ffmpeg`, `ffprobe`, `node`, `manim`, headless browser). Never invoke missing tools.
   - Ingest code evidence via `ks-run codemaps .`, `git diff`, PR diff, or changelog file.
2. **Editorial cut & visual surface routing:**
   - Target 45-60s (or `--duration`): title <=2s, outro <=3.5s, 3-4 scenes (~10-12s), <=3 beats per scene, <=14 beats total ordered headline -> user surface -> performance -> reliability.
   - Route every beat to an animated visual surface BEFORE coding (`ui-mock | architecture-flow | terminal-replay | diff-morph | checklist` last resort). Never invent fake UI for backend/CLI features.
3. **Two-layer beat script & caption overlay:**
   - Write `script-beats.json` separating `display` text (`JSON`, `CLI`, `gRPC`) from `spoken` text (if VO is generated) with monotonic `[start, end]` timestamps.
   - Use `drop | rail | embed` caption doctrine: minimal lower-third overlay composited on top of the full frame (center visuals at true `H/2`), max 1 earned `embed` headline word per beat (never overlapping).
4. **Build deterministic frame-driven motion:**
   - Drive every frame strictly from `t = frame / fps` (ban `Date.now()` / unseeded randomness), ease-out entrances, ease-in-out repositions, ease-in exits, velocity-matched cuts.
   - Pick renderer from installed toolchain (`html` headless capture, `remotion` with `renderStill` first, `manim` with `-ql` before `-qh`, or `ffmpeg` with `-pix_fmt yuv420p`). Render MP4 when `--render` or requested.
5. **Verify captions, streams & keyframes:**
   - Run `ks-run media-verify --captions script-beats.json --video <out.mp4> --extract-keyframes .ks-frames --max-duration 65`.
   - Inspect `10%`, `35%`, `65%`, `90%` keyframes for contrast (>=4.5:1), zero overlap/clipping, zero black/frozen frames, `yuv420p`, and A/V drift `< 0.15s`.

## Output
- Storyboard & beat script path, source project path, rendered video path (if rendered), `ks-run media-verify` JSON result, and verified keyframe paths.

## Input
$ARGUMENTS
