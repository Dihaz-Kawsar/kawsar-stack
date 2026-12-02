---
id: ks-plan-loop
name: Structured Plan & Critique Loop
tier: core
description: Write a 3-10 step dependency-ordered plan with per-step runnable checks, critique once in fresh context, then execute.
triggers: [plan, roadmap, multi-step, breakdown, accept, criteria]
---

# Structured Plan & Critique Loop

## When to Use
Multi-file changes, complex bug fixes, or phased tasks requiring ordered verification.

## Steps
1. **Read first:** Inspect target files, callers, and existing test configs before planning.
2. **Write a 3–10 step numbered plan (dependency-ordered):** Every step MUST include:
   - Exact files to touch
   - Concrete runnable acceptance check (command + expected outcome)
   - Rollback note if the step touches schemas, migrations, or shared contracts
3. **Fresh-pass critique (max 2 rounds):** Review cold for missing edge cases, obvious missing features, duplicated helpers, or unverified assumptions.
4. **Verify risky assumptions** with a cheap read-only command before editing.
5. **Execute 1 step per verified diff:** Run each step's check before moving on. If execution uncovers a broken invariant, revise the plan explicitly instead of hacking around it. After 2 failures on a step, run `SKILLS/ks-unstick/SKILL.md`.

## Stop When
All planned steps pass their acceptance checks and `python3 "${KAWSAR_STACK_DIR:-.}/SCRIPTS/submit_gate.py"` (or non-git hygiene check) is clean.

## Rules
- Never leave temporary plan scratch files inside the repository unless requested.
