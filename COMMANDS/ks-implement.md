---
id: ks-implement
name: ks-implement
command: /ks-implement
description: Execute a scoped feature or fix using Track A repro-first surgical edits, TDD when requested, and the anti-fake gate.
args: "[--tdd] <task or plan step>"
core:
  - CORE/KS-SYSTEM.md
skills:
  - SKILLS/ks-core-mode/SKILL.md
  - SKILLS/ks-verify-loop/SKILL.md
ks_agent: AGENTS/ks-autonomous-worker.md
subagents:
  - AGENTS/ks-fast-explorer.md
  - AGENTS/ks-adversarial-evaluator.md
rules:
  - RULES/common.md
scripts:
  - SCRIPTS/ks_lookup.py
  - SCRIPTS/filemap.py
  - SCRIPTS/submit_gate.py
auto_detect_stack: true
stack_inject:
  - rules
---

# /ks-implement

Implement a scoped feature or bug fix (Track A) with surgical root-cause edits, TDD when requested, and mechanical verification.

## Steps
1. **Single-Turn Discovery & Localization:**
   - Run ONE combined command: `ks-run lookup --detect-stack . "<task>"`. Read target files, callers, and existing helpers (`ks-run filemap <file>` on large files).
   - If `--tdd` is passed, read `SKILLS/ks-tdd/SKILL.md` and write a failing behavioral test first.
2. **6-Line Multi-Angle Brief:**
   - State requirements, edge/UX expectations, architecture/helper reuse, adversarial failure modes, preservation map, and exact proof command.
3. **Reproduce -> Surgical Edit -> Real Tests:**
   - Run narrow baseline first. Apply smallest DRY root-cause edit (preserve untouched features; zero symptom patches, truncation stubs, or fake tests).
   - Run repro + adversarial edge-case probes + wider suite (`exit 0` AND `> 0` tests). Escalate to `SKILLS/ks-unstick/SKILL.md` after 2 failed fixes.
4. **Anti-Fake Completion Gate (Includes Diff-Filtered Lint):**
   - Run `ks-run gate --double-confirm` (Pass 1 -> 3-persona audit + `--check-cmd` -> Pass 2 via `--audit - <<'EOF'` -> `KS-GATE-PASS`). Fix any local finding and re-run.

## Output
- 1-line goal, changed paths, exact verification commands + observed output, `KS-GATE-PASS` stamp, and external blockers only.

## Input
$ARGUMENTS
