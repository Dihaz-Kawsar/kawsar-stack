---
id: ks-learn
name: ks-learn
command: /ks-learn
description: Convert repeated session mistakes (>=2 occurrences) into durable repo guardrails proved by verification.
args: "[--reflect | --correct]"
core:
  - CORE/KS-SYSTEM.md
skills:
  - SKILLS/ks-lessons/SKILL.md
packs:
  - PACKS/agent-engineering/SKILL.md
ks_agent: AGENTS/ks-architect-planner.md
rules:
  - RULES/common.md
scripts:
  - SCRIPTS/build_registry.py
  - SCRIPTS/validate_stack.py
auto_detect_stack: false
---

# /ks-learn

Turn repeated mistakes (>=2 occurrences) into concise, durable tests, linter rules, hooks, or repo guidelines instead of bloated prose.

## Steps
1. **Mode dispatch:**
   - `--reflect` (default): audit the session for top <=3 recurring failure modes (skip 1-off typos).
   - `--correct`: take a specific user correction and trace its root cause.
2. **Encode at the strongest enforcement layer:**
   - Prefer deterministic code enforcement in order: automated test -> linter/typecheck rule -> hook/script -> minimal rule doc edit.
3. **Prove the guardrail catches the bug:**
   - Verify the new check fails against the bad pattern and passes against the clean pattern.
   - If editing Kawsar-Stack itself, run `ks-run build-registry` and `ks-run validate`.

## Output
- Root failure pattern, durable guardrail added (`file:line`), and proof that it catches the regression.

## Input
$ARGUMENTS
