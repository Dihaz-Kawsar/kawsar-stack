---
id: ks-review
name: ks-review
command: /ks-review
description: Run a cold-outsider code review on uncommitted changes, a branch diff, or a PR using structured-verdict-v1.
args: "[--base <branch> | --pr <num> | --files <paths>]"
core:
  - CORE/KS-SYSTEM.md
skills:
  - SKILLS/ks-review-loop/SKILL.md
  - SKILLS/ks-blast-radius/SKILL.md
ks_agent: AGENTS/ks-code-reviewer.md
rules:
  - RULES/common.md
scripts:
  - SCRIPTS/ks_lookup.py
  - SCRIPTS/filemap.py
  - SCRIPTS/submit_gate.py
auto_detect_stack: true
stack_inject:
  - rules
  - packs
  - agents
---

# /ks-review

Perform a cold, read-only outsider code review across correctness, edge cases, blast radius, security, and DRYness.

## Steps
1. **Collect real diff & context (read-only):**
   - Inspect exact `git diff` (or `--base <branch>`, `gh pr diff <num>`, or `--files <paths>`) plus ~30 surrounding lines and callers (`ks-run filemap <file>`).
   - Run `ks-run lookup --detect-stack .` and `ks-run gate --repo .` (Pass 1 inspection) to surface secrets, debug prints, duplicate helpers, and applicable language rules.
2. **Audit from 3 outsider lenses (prefer fresh-context subagent if available; otherwise cold self-audit):**
   - **Test Engineer:** Missing boundary/empty/malformed/error tests, false-green checks, non-idempotent state.
   - **QA / Product Engineer:** Unmet requirements, unclear error messages, broken edge UX/CLI states.
   - **Cold Code Reviewer:** Symptom patches (`if x is None: return`, empty `except`, `sleep()`, suppressions), duplicated helpers, untouched sibling callers, security boundaries.
3. **Verify every finding on disk:** Never report speculative issues; cite exact `file:line` (`measured`).

## Output (`structured-verdict-v1`)
- **Verdict:** `PASS | WARN | FAIL | BLOCKED`
- **Scope:** Exact files, line ranges, and commands inspected (`measured`).
- **Findings:** Numbered `F1 [BLOCKER|SHOULD|NIT] file:line - verified claim (measured) -> concrete fix`.
- **Checks Run:** Exact commands + observed outputs.
- **Open Risks:** Unverified external areas (`inferred`/`guessed`).

## Input
$ARGUMENTS
