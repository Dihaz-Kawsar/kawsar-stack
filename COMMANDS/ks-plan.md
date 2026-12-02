---
id: ks-plan
name: ks-plan
command: /ks-plan
description: Sharpen requirements, design minimal interfaces and boundaries, and write a verified step-by-step plan.
args: "[--sharpen] [--blueprint] <task>"
core:
  - CORE/KS-SYSTEM.md
skills:
  - SKILLS/ks-sharpen/SKILL.md
  - SKILLS/ks-blueprint/SKILL.md
  - SKILLS/ks-plan-loop/SKILL.md
ks_agent: AGENTS/ks-architect-planner.md
rules:
  - RULES/common.md
scripts:
  - SCRIPTS/ks_lookup.py
  - SCRIPTS/codemaps.py
  - SCRIPTS/filemap.py
auto_detect_stack: true
stack_inject:
  - rules
---

# /ks-plan

Clarify ambiguous requirements, evaluate minimal architecture options, and produce an actionable step-by-step plan before editing code.

## Steps
1. **Ground in actual codebase (read-only):**
   - Run `ks-run lookup --detect-stack .` and `ks-run codemaps .` (plus `ks-run filemap <file>` on large files).
   - Verify exact existing files, public interfaces, callers, and test runners on disk.
2. **Sharpen scope (`--sharpen` or when requirements are vague):**
   - Surface hidden edge cases, non-goals, and irreversible trade-offs. Ask concise clarifying questions only when genuine ambiguity blocks design.
3. **Minimal blueprint (`--blueprint` or >2 files / new interface):**
   - Compare 2 minimal designs in <=6 lines, choose the simpler root-cause architecture that reuses existing helpers, and trace callers/blast radius.
4. **Executable plan:**
   - Break work into small ordered steps, each with exact files to touch, concrete invariants, and an exact runnable verification command (`> 0` tests).

## Output
- Scoped goal, chosen minimal design (with trade-offs), ordered implementation steps with exact file paths, verification commands, and open external questions.

## Input
$ARGUMENTS
