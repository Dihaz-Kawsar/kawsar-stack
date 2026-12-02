---
id: ks-product-craft
name: ks-product-craft
tier: core
description: Experience-first greenfield product and feature creation combining multi-angle product thinking, complete UX states, and studio visual craft.
triggers: [build app, greenfield, create app, mvp, prototype, web app, interactive app, game, arena, product craft]
---

# Experience-First Product Craft (Track B)

## When to Use
Building a brand-new app, interactive tool, web experience, game/arena, or full-stack feature where an outsider judges both **functional reliability** AND **product/visual delight**.

## Core Doctrine
- **Ship Complete, Not Barebones:** Minimalism applies to surgical bug fixes (Track A), NEVER to greenfield product creation (Track B). An outsider should want to use and share the output immediately without filing 10 obvious feature requests.
- **Obvious-Feature Pass Before Coding:** For the domain requested, list the 3–5 controls/states a real user expects on first click (e.g., for an interactive app: keyboard shortcuts, reset/replay, pause/speed or filter controls, clear live feedback, responsive mobile layout, empty/error states) — implement the cohesive core cleanly without bloated unrequested side-modes.

## Steps
1. **6-Line Multi-Angle Pre-Execution Brief:**
   - **Product/User Angle:** Core user journey + top 3–5 obvious controls/states.
   - **Visual/Arch Angle:** Compare 2 aesthetic directions + clean state/module boundary (no god-files, no speculative abstractions).
   - **Adversarial Angle:** Top 2 edge/state bugs (double-click races, resize glitches, invalid input, empty data).
   - **Proof Command:** Exact runnable check + browser verification plan.
2. **Design & Build Cohesively:**
   - Pair with `SKILLS/ks-frontend-design/SKILL.md` for any visual surface: subject-authentic palette/theme (light or dark), expressive typography, >=65% focal stage dominance, and crisp motion choreography.
   - Keep core logic deterministic and cleanly separated from rendering/DOM wiring so logic can be verified directly.
3. **Polish-Before-Gate Verification:**
   - Run `ks-run ui-audit .` on frontend targets and fix all blockers and visual gaps.
   - Run real tests (`> 0` passing) plus >=1 adversarial state/input probe.
   - Render in a real browser over `localhost` at 1440px + 390px, click through every user control, verify 0 console/page errors, perform **1 decisive polish pass** for any visual or UX rough edge, and stop temporary servers.
   - Finish with `ks-run gate --double-confirm`.

## Stop When
Every requested and obvious user flow works end-to-end, 1440px + 390px visual QA and `ks-run ui-audit` pass, and `ks-run gate --double-confirm` emits `KS-GATE-PASS`.
