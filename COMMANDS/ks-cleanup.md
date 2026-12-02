---
id: ks-cleanup
name: ks-cleanup
command: /ks-cleanup
description: Strip AI slop, narration comments, lint suppressions, dead code, and duplicated helpers without changing behavior.
args: "[--files <paths>]"
core:
  - CORE/KS-SYSTEM.md
skills:
  - SKILLS/ks-quality-cleanup/SKILL.md
ks_agent: AGENTS/ks-comment-slop-auditor.md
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

# /ks-cleanup

Remove narration comments, dead code, unused imports, suppressions, and duplicated helpers while preserving exact external behavior.

## Steps
1. **Lock baseline behavior first:**
   - Run existing tests (`exit 0`, observed test count `> 0`) before touching any code.
   - Inspect target diff or `--files <paths>`.
2. **Targeted de-slop & DRY pass:**
   - Delete what-narration comments (keep only genuine *why* comments), dead code, unused variables/imports, temp debug logs, and single-implementation wrapper bloat.
   - Consolidate duplicated helpers appearing in >=2 files into 1 shared helper (check `ks-run gate --repo .` duplicate-helper scan).
   - Remove unjustified `# noqa`, `@ts-ignore`, or `as any` by fixing the underlying type/lint issue.
3. **Verify zero behavior regression:**
   - Run `ks-run lint --git-diff`, re-run full tests (`> 0` executed), and pass `ks-run gate --double-confirm`.

## Output
- Cleaned files, removed slop/duplicates summary, unchanged green test output (`> 0` tests), and `KS-GATE-PASS` stamp.

## Input
$ARGUMENTS
