---
id: ks-frontend-design
name: Frontend Design & Visual Audit
tier: core
description: Anti-generic-AI UI creation, token-first systems, WCAG 2.2 AA accessibility, responsive breakpoints, and evidence-scored visual audits.
triggers: [design, ui, ux, frontend, css, landing page, accessibility, a11y, audit]
---

# Frontend Design & Visual Audit

## When to Use
Building or auditing web interfaces, dashboards, landing pages, or component libraries.

## Steps
1. **5-Line Direction Note:** Purpose, audience, tone, one memorable focal point, and mode (`persuade | operate | read`).
2. **Tokens First:** Distinct display/body typography, 5–7 step type scale, 4–6 intentional hex colors, 4/8px spacing tokens scoped cleanly to root/container.
3. **Banned AI Defaults:** No generic purple-blue gradients, default Inter/Roboto display headings, emoji icons, centered hero + 3 identical cards, gratuitous glassmorphism, or lorem ipsum placeholder copy.
4. **WCAG 2.2 AA & States Floor:** Semantic HTML landmarks, ≥4.5:1 text contrast, visible keyboard focus, ≥44px touch targets, `prefers-reduced-motion`, plus loading, empty, error, disabled, and focus states.
5. **Responsive & Visual Verification (max 2 audit passes):**
   - Inspect rendered views at **390px (mobile), 768px (tablet), and 1440px (desktop)**; check horizontal overflow, text clipping, and broken images.
   - Score Hierarchy, Typography, Color, Spacing, States, Accessibility, and Copy (1–5); fix top 3–5 highest-impact issues in shared tokens/components and re-verify.
   - **No-browser fallback:** If no browser/renderer is available, inspect DOM/CSS/contrast statically and explicitly label visual rendering as `unverified` (never fake screenshots).

## Stop When
All breakpoints and states pass WCAG 2.2 AA with zero banned defaults and zero broken layout/overflow.
