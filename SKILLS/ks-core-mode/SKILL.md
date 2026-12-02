---
id: ks-core-mode
name: Core Execution Mode
tier: core
description: End-to-end disciplined execution playbook covering discovery, localization, non-git benchmarks, tool-failure recovery, and anti-fake verification.
triggers: [core, mode, workflow, discipline, execute, start, implement, feature]
---

# Core Execution Mode

## When to Use
Default execution workflow for every engineering, debugging, or benchmark task.

## Steps
1. **Auto-discover context:** Run `ks-run lookup --detect-stack .` once per repo and `ks-run lookup "<task or phase>"` when entering a new domain. Read returned rules, packs, and skills.
2. **Pre-Edit Contract:** Verify `pwd`, runtime/venv, and test runner, then state goal, root cause, target files/callers (`ks-run filemap <file>` on large files), and proof command in <=4 lines.
3. **Reproduce baseline:** Run the narrowest real check before editing. Confirm exit code and observed test count (`> 0`).
4. **Minimal root-cause edit:** Make one small, DRY edit at a time. Follow the 2-Strike circuit breaker (`SKILLS/ks-unstick/SKILL.md`) and banned symptom-patch rules in `CORE/KS-SYSTEM.md`.
5. **Lint & re-verify:** Run `ks-run lint --git-diff` (or `ks-run lint <files>` in non-git repos), then re-run repro + edge cases + wider suite.
6. **Anti-fake 3-persona gate:** Run `ks-run gate --double-confirm` (Pass 1 -> audit diff as Test Engineer, QA/Product Engineer, Cold Code Reviewer + run adversarial probes -> Pass 2 with `--check-cmd` and diff-cited `--audit-json` -> `KS-GATE-PASS`). Fix any finding and re-run from scratch.

## Stop When
Every prompt requirement, public entrypoint check, wider test suite (`> 0` tests), and `ks-run gate --double-confirm` pass after the final edit; or an irreversible action requires user approval.
