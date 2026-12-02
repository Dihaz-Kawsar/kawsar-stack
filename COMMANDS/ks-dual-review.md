---
id: ks-dual-review
name: ks-dual-review
command: /ks-dual-review
description: Run 2 independent fresh-context reviewers plus patch-judge reconciliation for high-stakes diffs.
args: "[--rounds 1-3] [--base <branch>]"
core:
  - CORE/KS-SYSTEM.md
skills:
  - SKILLS/ks-review-loop/SKILL.md
  - SKILLS/ks-swarm-arena/SKILL.md
ks_agent: AGENTS/ks-code-reviewer.md
subagents:
  - AGENTS/ks-patch-judge.md
rules:
  - RULES/common.md
scripts:
  - SCRIPTS/ks_lookup.py
  - SCRIPTS/submit_gate.py
auto_detect_stack: true
stack_inject:
  - rules
  - packs
  - agents
---

# /ks-dual-review

Run two independent cold reviewers and reconcile disagreements with a patch judge for high-stakes diffs.

## Steps
1. **Collect diff & stack context:**
   - Capture raw `git diff` (or `--base <branch>`) and run `ks-run lookup --detect-stack .` plus `ks-run gate --repo .`.
2. **Independent dual review (up to `--rounds`, default 1, max 3):**
   - Spawn 2 independent fresh-context reviewers (`AGENTS/ks-code-reviewer.md` + detected stack reviewer or security lens). If subagents are unavailable, execute two separate cold passes (Pass A: correctness/tests/edge cases; Pass B: security/blast-radius/DRY/root cause).
3. **Patch-judge reconciliation (`AGENTS/ks-patch-judge.md`):**
   - Verify every disputed finding directly against disk (`file:line`) and runnable tests — discard unverified speculation, keep all confirmed `BLOCKER` and `SHOULD` findings.
4. **Fix & re-verify (if editing):** Fix confirmed blockers and re-run `ks-run gate --double-confirm`.

## Output (`structured-verdict-v1`)
- **Verdict:** `PASS | WARN | FAIL | BLOCKED`
- **Scope:** Files/diff reviewed (`measured`).
- **Findings:** Reconciled numbered `F1 [BLOCKER|SHOULD|NIT] file:line - verified claim -> fix`.
- **Checks Run & Open Risks:** Commands observed and external blockers only.

## Input
$ARGUMENTS
