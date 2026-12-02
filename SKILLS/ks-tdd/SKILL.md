---
id: ks-tdd
name: ks-tdd
tier: core
description: Prove a true-red behavioral test fails for the exact bug, ban tautological/mock-heavy fake tests, apply minimal root-cause fix, and check sibling paths.
triggers: [tdd, test first, regression test, unit test, failing test, red green]
---

# Behavioral TDD & Anti-Fake-Test Discipline

## When to Use
Fixing bugs, building new logic, or hardening critical invariants against regressions and edge-case holes.

## Steps
1. **Write a true-red behavioral test first:**
   - Test observable behavior through the **real public entrypoint** (CLI, API handler, simulation step, parser, UI state) using Arrange-Act-Assert.
   - Pair the happy path with real **hole/edge/vulnerability probes**: empty/null input, malformed data, boundary limits, duplicate/idempotent calls, corrupted storage, or injection/path-escape attempts.
2. **Banned Fake Unit Tests (Strictly Forbidden):**
   - Never write tautological assertions (`assert True`, `expect(true).toBe(true)`, `assertEqual(1, 1)`).
   - Never write zero-assertion smoke tests that merely call a function and swallow errors (`except: pass` / `catch {}`).
   - Never mock the very function/module under test so the test only asserts your own mock's return value.
3. **Prove True Red:** Run the new test before modifying production code and verify it FAILS for the exact missing behavior or bug (not an import/syntax typo).
4. **Minimal Root-Cause Fix & Sibling Check:** Implement the smallest root-cause fix, check sibling callers/code paths for the same hole, and re-run (`exit 0` AND observed test count `> 0`).

## Stop When
Every new behavioral + edge-case test failed before the fix, passes after the fix (`> 0` executed tests), zero fake/tautological tests exist, and `ks-run gate --double-confirm` passes.
