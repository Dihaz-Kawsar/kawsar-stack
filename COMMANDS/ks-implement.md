---
id: ks-implement
name: ks-implement
command: /ks-implement
description: Execute a scoped feature or fix using repro-first, minimal-diff, verified steps and the anti-fake gate.
args: "[--tdd] <task or plan step>"
core:
  - CORE/KS-SYSTEM.md
skills:
  - SKILLS/ks-core-mode/SKILL.md
  - SKILLS/ks-verify-loop/SKILL.md
ks_agent: AGENTS/ks-autonomous-worker.md
subagents:
  - AGENTS/ks-adversarial-evaluator.md
rules:
  - RULES/common.md
scripts:
  - SCRIPTS/ks_lookup.py
  - SCRIPTS/filemap.py
  - SCRIPTS/lint_edit_check.py
  - SCRIPTS/submit_gate.py
auto_detect_stack: true
stack_inject:
  - rules
---

# /ks-implement

Implement a scoped feature or bug fix with minimal root-cause edits, TDD when requested, and mechanical verification.

## Steps
1. **Discover & localize:**
   - Run `ks-run lookup --detect-stack .` and `ks-run lookup "<task>"`. Read target files, callers, and existing utilities (`ks-run filemap <file>` on large files).
   - If `--tdd` is passed, also read `SKILLS/ks-tdd/SKILL.md` and write a failing behavioral test before touching production code.
2. **Pre-Edit Contract (<=4 lines):**
   - State requirements + edge cases, root cause/invariant, target files & reused helpers, and exact proof command.
3. **Reproduce -> Minimal Edit -> Lint -> Test:**
   - Run narrow baseline first. Apply smallest DRY root-cause edit (zero symptom patches, suppressions, or `TODO`/stubs).
   - Run `ks-run lint --git-diff` (or `ks-run lint <files>` in non-git repos), then re-run repro + adversarial edge-case probes + wider suite (`exit 0` and `> 0` tests).
   - Stop after 2 failed fixes on the same error and read `SKILLS/ks-unstick/SKILL.md`.
4. **Anti-Fake Completion Gate:**
   - Run `ks-run gate --double-confirm` (Pass 1 -> cold diff + 3-persona audit + `--check-cmd` -> Pass 2 `--audit-json` -> `KS-GATE-PASS`). Fix any local finding and re-run from scratch.

## Output
- 1-line goal, changed paths, exact verification commands + observed output, `KS-GATE-PASS` stamp, and external blockers only.

## Input
$ARGUMENTS
