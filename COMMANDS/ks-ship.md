---
id: ks-ship
name: ks-ship
command: /ks-ship
description: Open, monitor, adopt, revive, or ship a PR with clean verification gates and explicit merge authorization.
args: "[--ready | --merge | --watch <pr> | --revive <pr>]"
core:
  - CORE/KS-SYSTEM.md
skills:
  - SKILLS/ks-pr-ship/SKILL.md
ks_agent: AGENTS/ks-autonomous-worker.md
subagents:
  - AGENTS/ks-code-reviewer.md
rules:
  - RULES/common.md
scripts:
  - SCRIPTS/submit_gate.py
  - SCRIPTS/lint_edit_check.py
  - SCRIPTS/watch_pr.py
auto_detect_stack: false
---

# /ks-ship

Prepare, open, monitor, or revive a pull request without bypassing verification gates or merging without explicit user approval.

## Steps
1. **Pre-ship local verification:**
   - Confirm clean branch state (`git status`, `git diff --stat`), run full relevant tests (`> 0` executed), and pass `ks-run gate --double-confirm` (`KS-GATE-PASS`, includes diff-filtered lint).
2. **Mode dispatch:**
   - Default / `--ready`: push branch and create/update PR with concise summary, exact test commands + observed output, and risk notes (draft unless `--ready`).
   - `--watch <pr>`: poll CI checks and review threads with `ks-run watch-pr <pr>` (handles CheckRun + StatusContext + review baseline); fix verified CI/review findings and re-verify.
   - `--revive <pr>`: rebase/resolve conflicts on stale PR, re-run full test suite and `ks-run gate --double-confirm`, then push.
   - `--merge`: NEVER merge or force-push unless the user explicitly requested it and all required checks + reviews are green.

## Output
- Branch/PR URL, `KS-GATE-PASS` stamp, CI/review status (`measured`), and next action.

## Input
$ARGUMENTS
