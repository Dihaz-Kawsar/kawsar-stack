---
id: ks-migrate
name: ks-migrate
command: /ks-migrate
description: Execute safe repo-wide schema, database, dependency, or breaking API migrations with exhaustive caller tracing, rollback safety, and atomic cutover.
args: "<migration target or breaking change>"
core:
  - CORE/KS-SYSTEM.md
  - CORE/KS-MODES.md
skills:
  - SKILLS/ks-safe-migration/SKILL.md
  - SKILLS/ks-blast-radius/SKILL.md
packs:
  - PACKS/databases/SKILL.md
ks_agent: AGENTS/ks-autonomous-worker.md
subagents:
  - AGENTS/ks-fast-explorer.md
  - AGENTS/ks-code-reviewer.md
rules:
  - RULES/common.md
scripts:
  - SCRIPTS/ks_lookup.py
  - SCRIPTS/codemaps.py
  - SCRIPTS/submit_gate.py
auto_detect_stack: true
stack_inject:
  - rules
  - packs
---

# /ks-migrate

Execute zero-downtime or atomic repo-wide migrations without broken callers, half-migrated shims, or silent data loss.

## Steps
1. **Exhaustive Blast-Radius Audit:**
   - Run `ks-run lookup --detect-stack . "migration <target>"` and `ks-run codemaps .`.
   - Use `AGENTS/ks-fast-explorer.md` (or direct targeted grep) to list every direct caller, transitive caller, config/SQL reference, and test fixture across all 5 blast-radius levels (`SKILLS/ks-blast-radius/SKILL.md`).
2. **Choose Migration Plan (3 lines):**
   - For DB schemas / persisted data / external APIs: use **Expand -> Dual-Write/Backfill -> Cutover -> Contract** (`PACKS/databases/SKILL.md`).
   - For repo-internal API/SDK upgrades: use **Atomic Wave Cutover** updating all callers and tests cleanly.
3. **Migrate & Verify:**
   - Ensure migration scripts are idempotent and have a verified rollback or forward-fix path.
   - Update all callers and remove obsolete legacy shims; verify via `grep` that 0 stale references remain.
   - Test forward migration, idempotent re-run, error/rollback path, and full test suite (`> 0` passing).
   - Run `ks-run gate --double-confirm` and audit any `[OVERWRITE RISK]` warnings before passing.

## Output
- Caller inventory summary, changed paths, idempotency/rollback test output, and `KS-GATE-PASS` stamp.

## Input
$ARGUMENTS
