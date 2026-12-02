---
id: ks-core-mode
name: ks-core-mode
tier: core
description: End-to-end disciplined execution playbook covering Two-Track selection, discovery, localization, tool-failure recovery, and anti-fake verification.
triggers: [core, mode, workflow, discipline, execute, start, implement, feature]
---

# Core Execution Mode

## When to Use
Default execution workflow for engineering, debugging, greenfield creation, or benchmark tasks.

## Steps
1. **Single-turn discovery:** Run ONE combined call `ks-run lookup --detect-stack . "<task>"` (re-run on domain shifts) and select Track A (`FIX/REFACTOR`) or Track B (`CREATE/UI`).
2. **6-Line Multi-Angle Brief:** Verify `pwd`, runtime/venv, and test runner; state Track & goal, product/UX angle, visual/arch direction, adversarial failure modes, preservation map, and proof command (`ks-run filemap <file>` on large files).
3. **Execute cleanly:**
   - **Track A:** Reproduce baseline -> surgical root-cause edit (preserve untouched features) -> tests (`> 0`) + adversarial probes. Escalate to `SKILLS/ks-unstick/SKILL.md` after 2 failed fixes.
   - **Track B:** Build complete features + studio visuals (`SKILLS/ks-frontend-design/SKILL.md`) -> `ks-run ui-audit .` + live browser QA (1440px + 390px) + 1 polish pass BEFORE running the gate.
4. **Anti-fake completion gate (includes diff-filtered lint):** Run `ks-run gate --double-confirm` (Pass 1 -> 3-persona audit + `--check-cmd` -> Pass 2 via `--audit - <<'EOF'` -> `KS-GATE-PASS`). Fix any local finding and re-run.

## Stop When
Every prompt requirement, public entrypoint check, real test suite (`> 0` tests), and `ks-run gate --double-confirm` pass after the final edit; or an irreversible action requires user approval.
