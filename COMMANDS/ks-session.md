---
id: ks-session
name: ks-session
command: /ks-session
description: Save or resume handoff state outside git, append to decision ledger, or deliver a read-only catchup.
args: "[--save | --resume | --catchup]"
core:
  - CORE/KS-SYSTEM.md
skills:
  - SKILLS/ks-context-ledger/SKILL.md
ks_agent: AGENTS/ks-autonomous-worker.md
rules:
  - RULES/common.md
scripts:
  - SCRIPTS/submit_gate.py
auto_detect_stack: false
---

# /ks-session

Maintain clean cross-session handoff state without polluting git commits with scratch files.

## Steps
1. **Mode dispatch:**
   - `--save`: record current goal, completed verified steps (`measured`), exact changed files, failing/next check command, and open decisions in a gitignored handoff note (`PROGRESS.md` or `.ks-ledger.tsv`).
   - `--resume`: read existing handoff note + `git status` + `git diff --stat`, verify state on disk (never trust stale notes blindly), and state the exact next step.
   - `--catchup` (read-only): summarize recent commits, dirty tree, and active branch status with zero edits.
2. **Hygiene check:** Confirm no scratch or ledger files are accidentally staged for commit (`git status --short`).

## Output
- Structured handoff/catchup summary grounded in live `git status` and disk state.

## Input
$ARGUMENTS
