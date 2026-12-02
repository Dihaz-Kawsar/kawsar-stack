---
id: ks-unstick
name: 2-Strike Unstick Circuit Breaker
tier: core
description: Break doom-loops after 2 failed attempts by reverting debris, naming the shared hidden assumption, and probing 1 variable at a time.
triggers: [stuck, unstick, loop, failing, debug, root cause, retry]
---

# 2-Strike Unstick Circuit Breaker

## When to Use
Immediately when **2** different fixes fail the same check, or when tool/environment errors repeat.

## Steps
1. **STOP editing immediately.** Do not attempt a 3rd variation of the same guess.
2. **Revert broken partial edits** to a clean baseline before probing so debris doesn't mask signals.
3. **List both failed attempts** with exact commands, exit codes, and full error messages.
4. **Name the shared hidden assumption** in 1 sentence (what both attempts took for granted).
5. **Run 1 cheap yes/no diagnostic probe (change 1 variable only):**
   - Environment probe (`pwd`, `which`/venv, installed package version, env vars)
   - Minimal 10-line isolated repro outside the test harness
   - Direct state/input/output dump at the failing boundary
   - `git diff` / `git log` / `git bisect` to locate the exact breaking change
6. **Pivot cleanly:** If the assumption holds, list 3 genuinely different root-cause approaches, pick the simplest clean one, and resume `SKILLS/ks-verify-loop/SKILL.md`.

## Stop When
The root cause is isolated by a real `measured` probe, or after 2 unstick rounds (escalate clearly to the user with observed facts).

## Rules
- Never re-run an identical failing command unchanged or mask tool/env failures.
