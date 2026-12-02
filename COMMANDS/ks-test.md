---
id: ks-test
name: ks-test
command: /ks-test
description: Write failing behavioral tests first (TDD) or run localhost browser E2E QA verification.
args: "[--tdd | --e2e | --target <path>]"
core:
  - CORE/KS-SYSTEM.md
skills:
  - SKILLS/ks-tdd/SKILL.md
  - SKILLS/ks-verify-loop/SKILL.md
ks_agent: AGENTS/ks-build-test-resolver.md
subagents:
  - AGENTS/ks-adversarial-evaluator.md
rules:
  - RULES/common.md
scripts:
  - SCRIPTS/ks_lookup.py
  - SCRIPTS/lint_edit_check.py
  - SCRIPTS/submit_gate.py
auto_detect_stack: true
stack_inject:
  - rules
---

# /ks-test

Write high-signal behavioral tests (TDD) or execute live browser E2E QA with zero false-green runs.

## Steps
1. **Detect test runner & mode:**
   - Run `ks-run lookup --detect-stack .` and inspect repo test configuration.
   - `--e2e`: also read `SKILLS/ks-browser-qa/SKILL.md`, run against live app/localhost, verify console/network errors = 0, and shut down temporary servers afterward.
2. **Red -> Green -> Refactor (`--tdd`, default):**
   - Write Arrange-Act-Assert behavioral tests through public entrypoints covering happy path PLUS empty/null/boundary/malformed/error-path/idempotency cases.
   - Verify new tests FAIL for the right reason before writing the minimal production fix, then verify they PASS (`exit 0` and observed test count `> 0`).
3. **Lint & completion gate:**
   - Run full relevant test suite (`> 0` executed) and `ks-run gate --double-confirm` (includes diff-filtered lint and fake-test checks).

## Output
- Tests added/updated, exact test command + observed pass count (`> 0`), edge cases verified, and `KS-GATE-PASS` stamp.

## Input
$ARGUMENTS
