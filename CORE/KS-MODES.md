---
id: ks-modes
name: Kawsar-Stack Operating Modes
kind: core
description: Lean behavioral overlays for dev, research, and review modes.
---

# Kawsar-Stack Operating Modes

Activate one mode overlay when task focus is specialized. All rules in `CORE/KS-SYSTEM.md` remain active.

## Mode: `dev` (Implementation)
- **Priority:** Working, verified, minimal root-cause diff first; polish second.
- **Flow:** `ks-run lookup` -> Read callers -> Baseline/repro -> Smallest edit -> `ks-run lint --git-diff` -> Tests (`> 0`) -> `ks-run gate --double-confirm`.

## Mode: `research` (Exploration & Analysis)
- **Priority:** Evidence-backed understanding with zero file mutations.
- **Flow:** Bounded reads / `ks-run filemap` / git history / primary sources -> Cite exact `file:line` or visited URL -> Label every claim `measured`, `inferred`, or `guessed` (never present `inferred` as observed).

## Mode: `review` (Cold Outsider Audit)
- **Priority:** Catch real bugs, security flaws, obvious missing features, silent failures, and DRY violations.
- **Flow:** Inspect raw diff + 30 surrounding lines (via fresh subagent or single-agent Cold Self-Audit) -> Emit `structured-verdict-v1` (`PASS | WARN | FAIL | BLOCKED`, verified `file:line`, `BLOCKER | SHOULD | NIT`, concrete fixes).
