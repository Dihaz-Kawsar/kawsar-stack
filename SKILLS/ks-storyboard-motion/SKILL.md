---
id: ks-storyboard-motion
name: Code-to-Video Storyboard & Deterministic Motion
tier: core
description: Turns repos, diffs, PRs, or changelogs into storyboarded, caption-verified deterministic explainer videos.
triggers: [code2vid, storyboard, changelog video, explainer video, captions, keyframes, demo video]
---

# Code-to-Video Storyboard & Deterministic Motion

## When to Use
Converting a codebase, architecture, git diff, PR, or changelog into an animated HTML, Remotion, Manim, or FFmpeg explainer video.

## Steps
1. **Probe Toolchain & Ingest Source:**
   - Run `ks-run media-verify --probe-toolchain` to inspect installed binaries (`ffmpeg`, `ffprobe`, `node`, `manim`, headless browser). Never invoke a missing renderer.
   - Ingest target evidence via `ks-run codemaps .`, `git diff`, PR diff, or changelog file.
2. **Editorial Cut & Visual Surface Routing ("Visualize, Don't List"):**
   - Cap runtime (default 45-60s): title <=2s, outro <=3.5s, 3-4 content scenes (10-12s each), <=3 beats per scene; compress 30 raw commits down to <=14 crisp beats ordered headline -> user surface -> performance -> reliability.
   - Assign every beat a concrete animated visual surface BEFORE coding: `ui-mock`, `architecture-flow`, `terminal-replay`, `diff-morph`, or `checklist` (last resort). Never invent fake UI for CLI or backend-only items.
3. **Two-Layer Script & Timeline Clock (`script-beats.json`):**
   - Separate `display` text (`JSON`, `CLI`, `gRPC`, `v0.1.0`) from `spoken` phonetic text if voiceover is generated.
   - Drive every scene transition and highlight from timeline/audio timestamps (`[start, end]` seconds). If TTS omits word timing, use local forced alignment or deterministic beat timing; never ship empty captions.
4. **Caption Overlay Doctrine (`drop | rail | embed`):**
   - Drop filler words. Place default verbatim captions on a minimal lower-third overlay composited ON TOP of the full frame (center main visuals at true `H/2`; keep small critical text clear of the bottom ~8% center band).
   - Promote <=1 earned headline keyword per beat to an `embed` climax (never adjacent or overlapping).
5. **Deterministic Frame-Driven Build:**
   - Compute every animation strictly from `t = frame / fps` (ban `Date.now()` and unseeded randomness).
   - Apply ease-out entrances, ease-in-out repositions, ease-in exits, and velocity-matched seam cuts.
   - Pick renderer from installed toolchain (`html` headless capture, `remotion` with `renderStill` pre-check, `manim` with `-ql` preview before `-qh`, or `ffmpeg` filtergraph with `-pix_fmt yuv420p`).
6. **Mechanical Media Verification:**
   - Run `ks-run media-verify --captions script-beats.json --video out.mp4 --extract-keyframes .ks-frames --max-duration 65`.
   - Inspect extracted `10%`, `35%`, `65%`, `90%` keyframes for legible captions (>=4.5:1 contrast), zero text overlap/clipping, zero black/frozen frames, `yuv420p`, and A/V drift `< 0.15s`.

## Stop When
`ks-run media-verify` exits `0` AND all representative keyframes pass visual inspection.
