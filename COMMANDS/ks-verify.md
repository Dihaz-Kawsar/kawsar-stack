---
id: ks-verify
name: ks-verify
command: /ks-verify
description: Run the 6-phase verification ladder and anti-fake 3-perspective completion gate before declaring any task done.
args: "[--security] [--blast-radius]"
core:
  - CORE/KS-SYSTEM.md
skills:
  - SKILLS/ks-verify-loop/SKILL.md
ks_agent: AGENTS/ks-adversarial-evaluator.md
subagents:
  - AGENTS/ks-security-auditor.md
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

# /ks-verify

Execute the complete 6-phase verification ladder and mechanically enforced 3-perspective outsider audit before reporting completion.

## Steps
1. **Optional deep scopes:**
   - `--security`: also read `SKILLS/ks-security-review/SKILL.md` (or run `/ks-audit` for a full red-team audit).
   - `--blast-radius`: also read `SKILLS/ks-blast-radius/SKILL.md` and trace callers across 5 levels.
2. **6-Phase Verification Ladder (fresh outputs after last edit):**
   1. Build / compile
   2. Typecheck
   3. Diff-filtered syntax & lint (`ks-run lint --git-diff`, or `ks-run lint <files>` in non-git repos)
   4. Unit & integration tests (`exit 0` AND observed test count `> 0`)
   5. Real public-entrypoint runtime check + >=1 adversarial probe (empty/null/malformed/error/idempotent)
   6. Anti-fake completion gate: `ks-run gate --double-confirm` (Pass 1 -> 3-persona audit + `--check-cmd` -> Pass 2 `--audit-json` -> `KS-GATE-PASS:<fp>:<nonce>`)
3. **Mandatory Loop-Back & Anti-Punt Rule:**
   - If ANY phase or persona finds a fixable local defect, missing requirement, or untested edge case, fix it now and re-run from Phase 1. Never punt local defects into Open Risks.

## Output (`structured-verdict-v1`)
- **Verdict:** `PASS | WARN | FAIL | BLOCKED`
- **Scope & Checks Run:** Commands, exit codes, observed counts (`> 0`), `KS-GATE-PASS` stamp.
- **Findings & Open Risks:** Confirmed defects (must be 0 `BLOCKER` for `PASS`) and external blockers only.

## Input
$ARGUMENTS
