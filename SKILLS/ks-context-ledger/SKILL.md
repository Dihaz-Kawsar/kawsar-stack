---
id: ks-context-ledger
name: Context Reset, Decision Ledger & Catchup
tier: core
description: Externalize long-run state cleanly outside git (avoiding submit_gate collisions), compact at phase boundaries, and give live-verified read-only catchups.
triggers: [context, reset, ledger, progress, catchup, recall, memory, compact, handoff]
---

# Context Reset, Decision Ledger & Catchup

## When to Use
Long multi-phase runs, context pressure, or resuming/summarizing in-flight work.

## Storage Hygiene (Zero Git Pollution)
Store scratch handoff files **outside** git tracking (e.g., `/tmp/ks-session-<repo-name>/PROGRESS.md` and `/tmp/ks-session-<repo-name>/.ks-ledger.tsv`, or listed in `.git/info/exclude`). If written inside the repo, **delete them before running `submit_gate.py`** unless the user explicitly requested keeping them.

## Steps
1. **Decision Ledger (`.ks-ledger.tsv`):** Append TSV rows with header `ts	phase	decision	why	evidence	result`. Re-read goal row + last 10 rows before each step to prevent drift.
2. **Context Reset (`PROGRESS.md`, <150 lines):** At phase boundaries (never mid-edit while tests are broken), write `Goal`, `Done` (command + observed result), `Next`, `Open Questions`, and `Key Facts` (including failed approaches). On resume, verify live state first (`git status --short && git diff --stat && git log -5 --oneline`) before acting.
3. **Read-Only Catchup:** Check live state via fresh commands (never memory), summarize changes in `<100` plain words, and list only genuine pending user decisions.

## Stop When
State is cleanly persisted/verified, or after 3 consecutive resets/ledger rows without progress (escalate to user).
