---
id: rule-react
name: React Rules
kind: rule
description: Non-negotiable engineering footguns and verification rules for React.
---

# React Rules

Extends `RULES/common.md`.

## Non-Negotiable Footguns
- Derive state during render (never `useEffect` to sync props/state); keep render pure and side-effect free.
- Avoid fetch waterfalls, unstable keys (`index` on reorderable lists), and `'use client'` hydration mismatches.

## Verification
- `tsc --noEmit` + component/E2E tests using accessible roles/labels (`> 0` executed).
