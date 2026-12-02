---
id: ks-slides
name: ks-slides
command: /ks-slides
description: Build a zero-dependency animated HTML presentation or pitch deck with strict 16:9 viewport-fit verification, crisp typography, and keyboard navigation.
args: "<topic, repo, or deck outline>"
core:
  - CORE/KS-SYSTEM.md
  - CORE/KS-MODES.md
skills:
  - SKILLS/ks-slide-craft/SKILL.md
  - SKILLS/ks-frontend-design/SKILL.md
  - SKILLS/ks-browser-qa/SKILL.md
ks_agent: AGENTS/ks-autonomous-worker.md
rules:
  - RULES/common.md
  - RULES/web.md
scripts:
  - SCRIPTS/ks_lookup.py
  - SCRIPTS/ui_audit.py
  - SCRIPTS/submit_gate.py
auto_detect_stack: false
---

# /ks-slides

Activate **Track B (`create` mode)** to craft a zero-dependency, studio-grade animated HTML presentation or pitch deck (`SKILLS/ks-slide-craft/SKILL.md`).

## Steps
1. **Narrative & Visual Outline (6 lines):**
   - Ground any technical/product claims in real files on disk (zero fabricated metrics).
   - State audience, slide-by-slide arc with varied layout archetypes (title, big stat, split diagram, matrix, code spotlight, closing CTA), and subject-authentic light/dark palette + expressive display/body/mono typography.
2. **Build Self-Contained Deck:**
   - Enforce strict `100vw x 100dvh` viewport fit per slide (~40–60 words max per slide, crisp inline SVG diagrams/icons, zero clipping, zero internal scrollbars).
   - Include full keyboard navigation (`ArrowLeft`/`ArrowRight`/`Space`/`Home`/`End`/`G` overview grid/`F` fullscreen/`N` speaker notes), `#slide-N` URL hash sync, progress bar, slide counter, touch swipe, `@media print` PDF layout, and `prefers-reduced-motion` guard.
3. **Polish-Before-Gate Verification:**
   - Run `ks-run ui-audit .`.
   - Serve over `localhost`, step through every slide in a real browser at 1440x900 (plus 390px mobile spot-check) verifying zero clipped text, zero overflow, working keyboard shortcuts, and 0 console errors; perform 1 visual polish pass and stop temporary servers.
   - Run `ks-run gate --double-confirm`.

## Output
- Deck file path, slide count, `ks-run ui-audit` score, real browser viewport-fit verification, and `KS-GATE-PASS` stamp.

## Input
$ARGUMENTS
