---
id: pack-lang-js-ts
name: JS/TS, React, Vue, NestJS & Node Pack
tier: pack
description: Idiomatic TypeScript, React, Vue/Nuxt, Next/Vite, NestJS, and Node/Bun engineering patterns.
triggers: [typescript, javascript, react, vue, nuxt, nextjs, node, bun, vite, nestjs]
---

# JS/TS, React, Vue, NestJS & Node Pack

## When to Use
Loaded on demand for TypeScript, JavaScript, React, Vue/Nuxt, Next/Vite, NestJS, or Node/Bun repos.

## Core Practices
- **Package Manager Detection:** Detect from lockfile (`pnpm-lock.yaml` → `pnpm`, `yarn.lock` → `yarn`, `bun.lockb` → `bun`, else `npm`); never mix package managers.
- **TypeScript:** `strict: true`, discriminated unions over optional-property bags, `unknown` + runtime schema parsing at boundaries, `never` exhaustiveness, explicit ESM/CJS hygiene.
- **React & Next.js:** Compute derived state during render (avoid `useEffect` state sync); parallelize independent fetches; respect Server vs `'use client'` boundaries and hydration determinism; test via accessible roles/labels.
- **Vue / Nuxt:** `<script setup lang="ts">`, typed props/emits, shallow reactivity for large collections.
- **Node / Bun / NestJS:** Validate DTOs/payloads at route boundaries (NestJS `ValidationPipe` with `whitelist: true`), handle unhandled promise rejections, never block the event loop with sync I/O.

## Anti-Patterns
- `as any` casts hiding schema drift, `useEffect` fetch waterfalls, mutating shared state, swallowing rejected promises.

## Verification & Stop When
`tsc --noEmit`, repo linter, and unit tests (`vitest`/`jest`/`bun test`, `> 0` executed) all pass after final edit.
