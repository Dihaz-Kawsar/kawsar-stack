---
id: ks-mode
name: ks-mode
command: /ks-mode
description: Default Kawsar-Stack orchestrator mode that selects Track A (FIX) or Track B (CREATE/UI), auto-discovers stack assets, and enforces the anti-fake 3-persona gate.
args: "[<task or request>]"
core:
  - CORE/KS-SYSTEM.md
  - CORE/KS-MODES.md
skills:
  - SKILLS/ks-core-mode/SKILL.md
  - SKILLS/ks-verify-loop/SKILL.md
ks_agent: AGENTS/ks-autonomous-worker.md
subagents:
  - AGENTS/ks-fast-explorer.md
  - AGENTS/ks-code-reviewer.md
  - AGENTS/ks-adversarial-evaluator.md
rules:
  - RULES/common.md
scripts:
  - SCRIPTS/ks_lookup.py
  - SCRIPTS/ks_dispatch.py
  - SCRIPTS/filemap.py
  - SCRIPTS/submit_gate.py
auto_detect_stack: true
stack_inject:
  - rules
  - packs
  - agents
---

# /ks-mode

Default end-to-end orchestrator following `CORE/KS-SYSTEM.md` (Two-Track Switch + `KS-CONCISE` + Evidence-Forced Gate).

## Steps
1. **Single-Turn Discovery & Track Routing:**
   - Run ONE combined command: `ks-run lookup --detect-stack . "<task>"`. Read returned rules/packs/skills.
   - Select **Track A (`FIX/REFACTOR`)** or **Track B (`CREATE/UI`)**. Route directly to focused commands (`/ks-build`, `/ks-design`, `/ks-migrate`, `/ks-formal`, `/ks-slides`, `/ks-compress`, `/ks-plan`, `/ks-review`, `/ks-audit`, `/ks-perf`, `/ks-research`, `/ks-code2vid`, `/ks-ship`) when they match.
2. **6-Line Multi-Angle Brief & Execute:**
   - State the 6-Line Multi-Angle Pre-Execution Brief (goal, product/UX angle, visual/arch direction, adversarial failure modes, preservation map, proof command).
   - **Track A:** Reproduce -> surgical root-cause edit -> tests (`> 0`) + adversarial probes.
   - **Track B:** Build complete features + studio visuals -> `ks-run ui-audit .` + live browser QA (1440px + 390px) + 1 polish pass BEFORE running the gate.
   - Trigger `SKILLS/ks-unstick/SKILL.md` after 2 failed fixes on the same check.
3. **Anti-Fake Completion Gate (Includes Lint, Multi-Lang Fake-Test, Overwrite & Auto UI Audit):**
   - Run `ks-run gate --double-confirm` (non-git: `--files <paths...>`).
   - For Tier 2: Pass 1 prints `FINGERPRINT`, `NONCE`, and a `--audit - <<'EOF'` template (exit `3`). Complete the 3-perspective audit, fix any local defect (Anti-Punt Rule), then run Pass 2 via `--double-confirm --check-cmd "<test cmd>" --audit - <<'EOF'` for `KS-GATE-PASS:<fp>:<nonce>`.

## Output
- 1-line goal -> changed paths -> exact commands + observed results + `KS-GATE-PASS` -> external blockers only.

## Input
$ARGUMENTS
