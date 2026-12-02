---
id: ks-frontend-design
name: ks-frontend-design
tier: core
description: Studio-grade anti-AI-slop UI creation with bold art direction, expressive typography, motion choreography, WCAG 2.2 AA accessibility, and live browser visual critique.
triggers: [design, ui, ux, frontend, css, landing page, animation, motion, arena, game, dashboard, accessibility, a11y, audit]
---

# Frontend Design, Motion Craft & Visual Critique

## When to Use
Building, upgrading, or auditing web interfaces, interactive apps, arenas/games, dashboards, or landing pages.

## Effort Budget & Visual Dominance Rules
- Spend **60% of effort on focal visual impact, typography, lighting/depth, and motion feel** and **40% on clean lean logic**.
- **Focal Stage Dominance (Critical Layout Rule):** The primary hero, canvas, or workspace MUST command **>=65% of the desktop viewport width**. Use at most **1 compact sidebar** (e.g., `minmax(0, 1fr) 340px`) or a floating/collapsible HUD — **NEVER squeeze a primary stage or canvas between two sidebars** (3-column `270px | 1fr | 290px` layouts crush visual presence).
- Never burn 1,500+ lines on repetitive CSS or speculative side-modes while shipping flat gray boxes with weak animations.

## Steps
1. **5-Line Art Direction Brief:** Purpose, audience, mood, ONE unforgettable visual focal point, and interaction mode (`showcase | interactive-stage | operate | read`). Ask: *"Would I produce this exact look for any generic prompt?"* If yes, push the concept further into the subject's world.
2. **Expressive Typography & Palette Tokens First:**
   - Pair a characterful display face (e.g., `Syne`, `Chakra Petch`, `Space Grotesk`, `Instrument Serif`, `Archivo Black`, `Fraunces` via Google Fonts/`@font-face` with crisp fallbacks) with a clean body face and tabular monospace HUD (`font-variant-numeric: tabular-nums`). Never use bare `system-ui`/`Helvetica Neue`/`Inter`/`Roboto` for display headings.
   - Build layered depth: deep recessed canvas, elevated focal stage with directional key lighting/rim highlights, crisp borders, and high-energy domain-authentic accent colors (ban BOTH generic purple-blue AI gradients AND timid lifeless flat gray-on-gray).
3. **Mandatory Motion, Canvas VFX & Tactile Choreography:**
   - **Page & UI choreography:** Orchestrated entrance stagger (`animation-delay` cascade), custom easing curves (`cubic-bezier(0.22, 1, 0.36, 1)` ease-out, snappy press recoil), smooth meter/tab/card state transitions, animated active indicators.
   - **Interactive stages / canvases / arenas:** Use additive glow blending (`ctx.globalCompositeOperation = 'lighter'`) for energy beams, sparks, and impacts; multi-stop radial/linear gradients; glowing kinetic trails; telegraphing wind-ups; impact hit-stop (30-60ms freeze-frame); directional shockwaves; knockback/screen-shake; dramatic callout/KO banners; and crisp floating HUD — all gated cleanly by `@media (prefers-reduced-motion: reduce)`.
4. **WCAG 2.2 AA & Complete States Floor:**
   - Semantic landmarks (`<main>`, `<header>`, `<nav>`), >=4.5:1 contrast, visible `:focus-visible`, >=44px touch targets, alt text, plus hover, active, loading, empty, error, and disabled states. Zero emoji-as-icons (use crisp inline SVG) and zero placeholder copy.
5. **Mechanical Craft Audit + Live Browser Visual Critique (max 2 passes):**
   - Run `ks-run ui-audit .` immediately after styling to catch system display fonts, weak `@keyframes` counts, missing easing curves, a11y gaps, or CSS bloat.
   - Render over `localhost` in a real browser at **1440px (desktop)** and **390px (mobile)** and inspect screenshots as a harsh Creative Director (Visual Impact 35%, Motion/Feel 25%, Typography/Hierarchy 25%, A11y/Responsive 15%).
   - Ask cold: *"Does this look like a custom studio build that feels alive, or a flat developer prototype?"* Fix the top 3 highest-impact visual/motion gaps in one clean batch and re-capture. (If no browser is available, state `visual rendering: unverified` honestly.)

## Stop When
`ks-run ui-audit .` reports zero blockers and strong motion/typography, real browser screenshots at 1440px + 390px show zero overflow/console errors, and the focal visual centerpiece feels genuinely alive and distinct.
