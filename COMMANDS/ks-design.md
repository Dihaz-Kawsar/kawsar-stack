---
id: ks-design
name: ks-design
command: /ks-design
description: Build or visually audit frontend interfaces with studio-grade art direction, expressive typography, motion choreography, WCAG 2.2 AA accessibility, and live browser QA.
args: "[--audit | --build] <page or component>"
core:
  - CORE/KS-SYSTEM.md
skills:
  - SKILLS/ks-frontend-design/SKILL.md
  - SKILLS/ks-browser-qa/SKILL.md
ks_agent: AGENTS/ks-autonomous-worker.md
subagents:
  - AGENTS/stack-reviewers/ks-reviewer-web-js.md
rules:
  - RULES/common.md
  - RULES/web.md
  - RULES/react.md
  - RULES/typescript.md
scripts:
  - SCRIPTS/ks_lookup.py
  - SCRIPTS/ui_audit.py
  - SCRIPTS/lint_edit_check.py
  - SCRIPTS/submit_gate.py
auto_detect_stack: false
---

# /ks-design

Build or visually audit frontend UI that feels studio-crafted, responsive, animated, and alive — never a generic AI template and never a flat timid developer prototype.

## Steps
1. **5-Line Art Direction Brief & Scope Calibration:**
   - Inspect existing design tokens/components if editing an existing app.
   - State purpose, mood, ONE unforgettable focal centerpiece, display/body font pairing, and color energy.
   - **Effort Split & Layout Dominance:** Invest 60% of effort in focal visual impact, lighting/depth, typography, and motion feel, and 40% in clean lean logic. Give the primary hero/canvas/stage **>=65% of desktop viewport width** (at most 1 compact sidebar or floating HUD — NEVER squeeze a canvas/stage between two sidebars).
2. **Build (`--build`, default) or Audit (`--audit`, read-only):**
   - **Expressive Typography & Depth:** Load a distinct display font (not bare `system-ui`/`Helvetica Neue`/`Inter`/`Roboto` for display headings), directional lighting/rim highlights, sharp hierarchy, and crisp inline SVG icons (zero emoji-as-icons, zero lorem ipsum).
   - **Rich Motion & Canvas VFX:** Add orchestrated entrance stagger, `cubic-bezier(0.22, 1, 0.36, 1)` transitions, tactile hover/press states, and — for interactive stages/arenas/demos — additive glow blending (`globalCompositeOperation = 'lighter'`), layered gradients, kinetic trails, telegraphing wind-ups, impact hit-stop, shockwaves, and dramatic callout banners (all respecting `prefers-reduced-motion`).
   - **WCAG 2.2 AA Floor:** Semantic landmarks, >=4.5:1 text contrast, visible `:focus-visible`, >=44px touch targets, and explicit empty/loading/error/disabled states.
3. **Static Craft Audit + Live Browser Visual Critique:**
   - Run `ks-run ui-audit .` to verify typography, `@keyframes` motion richness, easing curves, a11y, and lean CSS.
   - Serve over `localhost`, open in a real browser (`agent-browser` / Playwright / host browser), verify 0 console/page/network errors, inspect desktop (1440px) + mobile (390px) screenshots cold as a Creative Director, execute 1 high-impact visual polish pass if anything looks flat or static, and stop temporary servers afterward.
   - If files were edited, pass `ks-run gate --double-confirm`.

## Output
- Changed paths (or read-only audit findings in `structured-verdict-v1`), `ks-run ui-audit` score, live browser checks at 1440px + 390px, and `KS-GATE-PASS` stamp for edits.

## Input
$ARGUMENTS
