---
id: ks-frontend-design
name: ks-frontend-design
tier: core
description: Studio-grade anti-AI-slop UI creation with subject-authentic art direction, expressive typography, motion choreography, WCAG 2.2 AA accessibility, and live browser critique.
triggers: [design, ui, ux, frontend, css, landing page, animation, motion, game, dashboard, accessibility, a11y, visual audit]
---

# Frontend Design, Motion Craft & Visual Critique

## When to Use
Building, upgrading, or auditing web interfaces, interactive apps, arenas/games, dashboards, or landing pages (Track B: Experience-First).

## Art Direction & Visual Dominance Rules
- **Subject-Authentic Theme (Zero Cliché Bias):** Derive light vs dark mode, color temperature, surface texture, and motion energy from the *subject's world* — crisp sunlit editorial, warm tactile paper, clean studio SaaS, OR kinetic dark arena when the subject demands it. Never default to dark-mode neon or purple-blue AI gradients on unrelated products.
- **2-Direction Mini-Comparison:** Before coding greenfield UI, compare 2 genuinely distinct visual directions in 2 terse lines and commit to the bolder, more original one.
- **Focal Stage Dominance:** The primary hero, canvas, or workspace MUST command **>=65% of desktop viewport width**. Use at most **1 compact sidebar** (e.g., `minmax(0, 1fr) 340px`) or a floating/collapsible HUD — **NEVER squeeze a primary canvas/stage between two sidebars** (`270px | 1fr | 290px`).
- **Complete Feature & Polish Floor:** Invest deeply in focal visual impact, lighting/depth, expressive typography, smooth animations, AND obvious user controls (keyboard shortcuts, reset/undo, speed/sound/filter toggles where appropriate). Never ship flat developer prototypes or timid gray boxes.

## Steps
1. **Art Direction Brief (5 lines):** Subject world, chosen direction (from 2-way comparison), ONE unforgettable focal centerpiece, display/body/mono font pairing, and interaction mode (`showcase | interactive-stage | operate | read`).
2. **Expressive Typography & Layered Depth:**
   - Load a characterful display face (`Syne`, `Chakra Petch`, `Space Grotesk`, `Instrument Serif`, `Fraunces`, `Archivo Black`, `Plus Jakarta Sans`, `JetBrains Mono` via Google Fonts/`@font-face`/`next/font`) with tabular numerals (`font-variant-numeric: tabular-nums`) for live readouts. Never use bare `system-ui`/`Helvetica Neue`/`Inter`/`Roboto` for display headings.
   - Craft layered depth with intentional lighting, crisp surface contrast, hairline borders, and high-craft inline SVG icons (zero emoji-as-icons, zero lorem ipsum, zero generic stock marketing copy).
3. **Motion Choreography & Interactive VFX:**
   - **UI choreography:** Orchestrated entrance stagger (`animation-delay` cascade), purposeful easing curves (`cubic-bezier(0.22, 1, 0.36, 1)` ease-out, tactile press recoil), animated active tabs/meters/state shifts.
   - **Animated canvases / games / arenas:** Use additive glow blending (`ctx.globalCompositeOperation = 'lighter'`) for energy beams/sparks/impacts, multi-stop gradients, kinetic trails, wind-up telegraphs, impact hit-stop (30-60ms freeze-frame), shockwaves, directional recoil/shake, and crisp floating HUD.
   - Gate all non-essential motion cleanly with `@media (prefers-reduced-motion: reduce)`.
4. **WCAG 2.2 AA & Complete States:**
   - `<html lang="...">`, `<meta name="viewport">` (never `user-scalable=no`), semantic `<main>`/`<header>`/`<nav>`, >=4.5:1 contrast, visible `:focus-visible`, >=44px touch targets, `100dvh` mobile safe height, `alt` text on images, plus hover/active/loading/empty/error/disabled states.
5. **Polish-Before-Gate Audit + Live Browser Critique:**
   - Run `ks-run ui-audit .` and fix all blockers and meaningful visual/motion gaps.
   - Serve over `localhost`, inspect real browser screenshots at **1440px (desktop)** and **390px (mobile)** as a harsh Creative Director (Visual Impact 35%, Motion/Feel 25%, Typography/Hierarchy 25%, A11y/Responsive 15%), execute **1 decisive visual polish pass**, re-capture to confirm 0 overflow and 0 console errors, stop temporary servers, and THEN run `ks-run gate --double-confirm`.

## Stop When
`ks-run ui-audit .` has 0 blockers and high craft score, 1440px + 390px browser screenshots verify zero overflow/console errors and genuine studio polish, and `ks-run gate --double-confirm` passes.
