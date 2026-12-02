---
id: ks-modes
name: Kawsar-Stack Operating Modes
kind: core
description: Lean behavioral overlays for create, dev, research, and review modes.
---

# Kawsar-Stack Operating Modes

Activate one mode overlay when task focus is specialized. All rules in `CORE/KS-SYSTEM.md` remain active.

## Mode: `create` (Track B — Greenfield App, UI & Feature Craft)
- **Priority:** Complete, distinctive, slop-free product experience (visual impact, motion, obvious UX features, and solid logic).
- **Flow:** 6-line Multi-Angle Brief -> 2-direction comparison -> build complete app/UI -> `ks-run ui-audit .` + live browser QA (1440px + 390px) + 1 visual polish pass -> `ks-run gate --double-confirm`.

## Mode: `dev` (Track A — Bug Fix, Refactor & Surgical Implementation)
- **Priority:** Working, verified, smallest root-cause diff; preserve untouched features.
- **Flow:** `ks-run lookup` -> Read callers -> Baseline/repro -> Surgical edit -> Tests (`> 0`) + adversarial probes -> `ks-run gate --double-confirm`.

## Mode: `research` (Exploration & Analysis)
- **Priority:** Evidence-backed understanding with zero file mutations.
- **Flow:** Bounded reads / `ks-run filemap` / `AGENTS/ks-fast-explorer.md` / primary sources -> Cite exact `file:line` or URL -> Label claims `measured`, `inferred`, or `guessed` (never compress user-facing research reports).

## Mode: `review` (Cold Outsider Audit)
- **Priority:** Catch real bugs, security flaws, overwrites, missing features, silent failures, and DRY violations.
- **Flow:** Inspect raw diff + 30 surrounding lines (fresh subagent or Cold Self-Audit) -> Emit `structured-verdict-v1` (`PASS | WARN | FAIL | BLOCKED`, verified `file:line`, `BLOCKER | SHOULD | NIT`, concrete fixes).
