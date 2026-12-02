---
id: ks-build-fix
name: ks-build-fix
command: /ks-build-fix
description: Fix build, typecheck, test, or lint failures one root cause at a time with a strict 2-strike unstick breaker.
args: "[--cmd <build-or-test-command>]"
core:
  - CORE/KS-SYSTEM.md
skills:
  - SKILLS/ks-unstick/SKILL.md
  - SKILLS/ks-verify-loop/SKILL.md
ks_agent: AGENTS/ks-build-test-resolver.md
rules:
  - RULES/common.md
scripts:
  - SCRIPTS/ks_lookup.py
  - SCRIPTS/lint_edit_check.py
  - SCRIPTS/filemap.py
  - SCRIPTS/submit_gate.py
auto_detect_stack: true
stack_inject:
  - rules
---

# /ks-build-fix

Resolve failing builds, typechecks, linters, or broken tests one root cause at a time without suppressions or symptom patches.

## Steps
1. **Reproduce exact failure:**
   - Run `--cmd` (or the repo's real build/typecheck/test command with `set -o pipefail`). Capture the first root failure — do not chase downstream cascading errors.
2. **Localize & fix root cause:**
   - Read exact failing lines and callers (`ks-run filemap <file>` on large files).
   - Apply the smallest root-cause fix. Banned: `# noqa`, `@ts-ignore`, `@ts-nocheck`, `as any`, empty `except:`/`catch {}`, `sleep()`, or weakened test assertions.
3. **2-Strike Circuit Breaker:**
   - Re-run `ks-run lint --git-diff` and the failing command.
   - If 2 different fixes fail the same check, STOP editing, revert partial debris, name the shared hidden assumption in 1 sentence, and run 1 cheap yes/no diagnostic probe before editing again.
4. **Full suite & completion gate:**
   - Confirm full build/typecheck/tests pass (`exit 0`, observed test count `> 0`) and pass `ks-run gate --double-confirm`.

## Output
- Root cause (`file:line`), minimal fix applied, exact green command output (`> 0` tests), and `KS-GATE-PASS` stamp.

## Input
$ARGUMENTS
