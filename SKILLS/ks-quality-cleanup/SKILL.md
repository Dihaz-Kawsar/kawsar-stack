---
id: ks-quality-cleanup
name: Code Quality, DRY & Slop Cleanup
tier: core
description: Scan touched files for duplicated helpers, strip narration comments/suppressions/dead code, and verify local production readiness.
triggers: [cleanup, refactor, dry, comments, dead code, audit, simplify]
---

# Code Quality, DRY & Slop Cleanup

## When to Use
After implementing a feature/fix, or when running `/ks-cleanup`.

## Steps
1. **Cross-file DRY & duplication scan:** Run `python3 "${KAWSAR_STACK_DIR:-.}/SCRIPTS/submit_gate.py"` and inspect all touched files for helpers/parsers/validators repeated in ≥2 places. Collapse ≥2 uses into 1 clean shared helper; replace trivial 1-off wrappers with stdlib calls or idiomatic one-liners.
2. **Comment, dead-code & suppression audit:** Spawn `AGENTS/ks-comment-slop-auditor.md` (or run a Cold Self-Audit pass in single-agent harnesses) to flag:
   - Narration comments (*what* instead of *why*), banner separators, dead imports/vars, commented-out code
   - Debug prints and lint/type suppressions (`@ts-ignore`, `noqa`, `eslint-disable`, `as any`) hiding workarounds (`MUST REFACTOR`)
3. **Unwind over-abstraction:** Inline single-use wrapper classes/modules and flatten deep nesting via early returns.
4. **Re-verify after cleanup:** Run `lint_edit_check.py --git-diff`, the full relevant test suite (`> 0` tests), and `submit_gate.py`.

## Stop When
Diff is minimal, DRY, comment-clean, and all tests pass after cleanup (never alter intended external behavior).
