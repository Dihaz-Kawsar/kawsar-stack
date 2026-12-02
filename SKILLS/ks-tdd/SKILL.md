---
id: ks-tdd
name: Behavioral Bug-Fix TDD
tier: core
description: Prove a true-red behavioral test fails for the exact bug, apply the minimal root-cause fix, and check sibling paths.
triggers: [tdd, failing test, unit test, regression test, bug fix]
---

# Behavioral Bug-Fix TDD

## When to Use
Bug fixes with a local test runner, or whenever behavioral regression coverage is needed.

## Steps
1. **Pin down repro & detect test runner:** Confirm exact inputs, expected behavior, and actual failure using the repo's real test runner.
2. **Match local test style:** Inspect the nearest existing test file and reuse its fixtures/helpers.
3. **Write the smallest behavioral test:** Test observable behavior through the public entrypoint (plus boundary/negative case), not private internals.
4. **Prove TRUE red:** Run the test and confirm it fails *specifically on the target assertion/behavior*—not an import, syntax, or fixture error.
5. **Apply minimal root-cause fix + sibling scan:** Fix the upstream cause and check sibling code paths for the exact same bug class.
6. **Verify green + surrounding suite:** Run `python3 "${KAWSAR_STACK_DIR:-.}/SCRIPTS/lint_edit_check.py" --git-diff`, the new test (`> 0` executed), and the surrounding suite.

## Stop When
The test proves true red before the fix, green (`> 0` executed) after the fix, and the surrounding suite passes.
- **2-Strike Circuit Breaker:** After **2** failed fix attempts on the same check, STOP and run `SKILLS/ks-unstick/SKILL.md`.

## Rules
- If a formal unit test is impractical, use the closest runnable repro script and **delete it before running `submit_gate.py`**.
- Never weaken assertions, hardcode test inputs, or mock away the system under test.
