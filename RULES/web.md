---
id: rule-web
name: Web & Accessibility Rules
kind: rule
description: Non-negotiable engineering footguns and verification rules for Web & Accessibility.
---

# Web & Accessibility Rules

Extends `RULES/common.md`.

## Non-Negotiable Footguns
- Enforce semantic HTML landmarks, ≥4.5:1 text contrast, keyboard navigation, visible focus rings, ≥44px touch targets, and `prefers-reduced-motion`.
- Escape untrusted HTML (ban raw `innerHTML` with user data); enforce secure cookies, CORS, CSRF, and CSP headers.

## Verification
- Render & inspect at 390px/768px/1440px (or static DOM/CSS check if headless browser unavailable).
