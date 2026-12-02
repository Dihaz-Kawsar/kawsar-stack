---
id: rule-typescript
name: TypeScript Rules
kind: rule
description: Non-negotiable engineering footguns and verification rules for TypeScript.
---

# TypeScript Rules

Extends `RULES/common.md`.

## Non-Negotiable Footguns
- Enable `strict: true`; ban `any` and unsafe `as` casts (use `unknown` + runtime schema narrowing at boundaries).
- Prefer discriminated unions over optional-property bags; enforce `never` exhaustiveness checks.
- Match repo lockfile package manager (`pnpm`/`yarn`/`bun`/`npm`); never leave floating unawaited promises.

## Verification
- `tsc --noEmit` + repo linter + unit tests (`> 0` executed).
