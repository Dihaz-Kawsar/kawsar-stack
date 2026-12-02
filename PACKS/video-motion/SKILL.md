---
id: pack-video-motion
name: Programmatic Video & Motion Design Craft Pack
tier: pack
description: Framework-agnostic motion doctrine (easing curves, match-cuts, seams, captions) plus Remotion, Manim, and FFmpeg workflows.
triggers: [video, motion, animation, remotion, manim, ffmpeg, gsap, captions, transitions]
---

# Programmatic Video & Motion Design Craft Pack

## When to Use
Building programmatic videos, animations, or motion graphics with Remotion, Manim, HTML/GSAP, or FFmpeg.
- **Prerequisite Check:** Verify installed toolchain (`ffmpeg -version`, `node --version`, `manim --version`) before invoking render commands.

## Framework-Agnostic Motion Doctrine
- **Easing Curves:** Use ease-out for entrances (fast arrival, crisp settle), ease-in-out for repositions, and ease-in for exits; ban robotic linear easing on UI/camera moves (except continuous ambient loops).
- **Velocity-Matched Seams:** Cut on peak motion velocity, never dead static frames; maintain directional continuity across scene transitions.
- **Typography & Captions:** High-contrast caption rail, safe margins (≥5% inset), readable dwell time (≥1.5s per short phrase), zero overlapping text.
- **Determinism & Renderers:** Drive every frame purely from `frame / fps` (never `Date.now()` or unseeded randomness).
  - **Remotion:** Validate stills with `renderStill` on key frames before full `renderMedia`.
  - **Manim:** Iterate with `-ql` (low quality preview) before `-qh` final render.
  - **FFmpeg:** Always set `-pix_fmt yuv420p` for universal playback compatibility and verify audio/video duration sync with `ffprobe`.

## Anti-Patterns
- Wall-clock animation timers, unreadable sub-second captions, rendering 4K before inspecting keyframe stills.

## Verification & Stop When
Representative keyframes and rendered clip pass visual/seam/audio-sync inspection via `ffprobe` and frame checks.
