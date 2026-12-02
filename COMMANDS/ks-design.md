---
id: ks-design
name: ks-design
command: /ks-design
description: Build or visually audit frontend interfaces with subject-authentic art direction, expressive typography, rich motion, WCAG 2.2 AA accessibility, and live browser polish.
args: "[--audit | --build] <page or component>"
core:
  - CORE/KS-SYSTEM.md
  - CORE/KS-MODES.md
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
  - SCRIPTS/submit_gate.py
auto_detect_stack: false
---

# /ks-design

Activate **Track B (`create` mode)** for `--build` (default), or read-only `review` mode for `--audit`. Build studio-crafted, distinctive, animated, responsive UI — never a generic AI template or flat developer prototype.

## Steps
1. **Art Direction & 2-Direction Comparison (5 lines):**
   - Inspect existing tokens/components if editing an existing app (preserve untouched features).
   - Compare 2 distinct visual directions in 2 lines — choose light vs dark mode, palette, typography, and motion energy from the *subject's world* (never force dark-mode neon or purple-blue gradients onto unrelated subjects) — and commit to the bolder one.
   - **Layout Dominance:** Give the primary hero/canvas/stage **>=65% desktop viewport width** with at most 1 compact sidebar or floating HUD (never squeeze a canvas between two sidebars).
2. **Build (`--build`) or Audit (`--audit`, read-only):**
   - **Typography & Depth:** Characterful display font (`@font-face`/Google Fonts/`next/font`, never bare `system-ui`/`Inter`/`Roboto` for display headings), tabular-nums for live metrics, layered lighting/contrast, crisp inline SVG icons, zero lorem ipsum or stock AI copy.
   - **Motion & Complete Controls:** Orchestrated entrance stagger, custom `cubic-bezier` curves, tactile hover/press states, complete obvious user controls (keyboard shortcuts, reset/state toggles), and additive glow/trails/hit-stop/shockwaves for animated canvases — all gated by `prefers-reduced-motion`.
   - **WCAG 2.2 AA:** `<html lang>`, viewport meta (no `user-scalable=no`), `<main>` landmark, >=4.5:1 contrast, `:focus-visible`, >=44px touch targets, `100dvh` safe height, and loading/empty/error states.
3. **Polish-Before-Gate Critique & Verification:**
   - Run `ks-run ui-audit .` and fix blockers/craft gaps.
   - Serve over `localhost`, open in a real browser at **1440px** and **390px**, verify 0 console/network errors and 0 overflow, critique cold as a Creative Director, execute **1 decisive visual polish pass**, re-verify, and stop temporary servers.
   - Run `ks-run gate --double-confirm` after the final polish edit.

## Output
- Changed paths (or read-only `structured-verdict-v1` audit), `ks-run ui-audit` score, 1440px + 390px browser proof, and `KS-GATE-PASS` stamp.

## Input
$ARGUMENTS
