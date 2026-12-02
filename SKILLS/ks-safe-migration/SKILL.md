---
id: ks-safe-migration
name: ks-safe-migration
tier: core
description: Zero-downtime repo-wide schema, database, dependency, and API migrations with exhaustive caller tracing, rollback safety, and atomic cutover.
triggers: [migrate, migration, schema change, api migration, upgrade framework, rename symbol, breaking change, cutover, backfill]
---

# Safe Repo-Wide Schema, API & Dependency Migration

## When to Use
Migrating database schemas, renaming/upgrading public APIs, replacing core dependencies, or executing multi-file breaking refactors safely.

## Steps
1. **Exhaustive Blast-Radius & Caller Inventory:**
   - Run `ks-run codemaps .` and trace all 5 blast-radius levels (`SKILLS/ks-blast-radius/SKILL.md`): direct callers, transitive callers, dynamic/string/config/SQL references, tests/fixtures, and external contracts.
   - If SQL/ORM/database files are present, load `PACKS/databases/SKILL.md` (expand-and-contract pattern, non-blocking indexes, lock-timeout guards).
2. **Choose Migration Strategy (3-line comparison):**
   - **Expand -> Dual-Write/Backfill -> Cutover -> Contract** (required for zero-downtime DB schemas, persisted state, and external APIs).
   - **Atomic Wave Cutover** (for internal repo-only API/SDK upgrades where all callers deploy together).
3. **Execute Incrementally with Rollback & Idempotency:**
   - Ensure every migration/backfill script is idempotent on re-run and has a tested down/rollback path (or explicit forward-fix plan).
   - Update every caller wave and test fixture; never leave half-migrated dual paths or dead legacy shims behind after cutover.
   - Verify with `grep` that zero stale references to removed symbols/columns/APIs remain.
4. **Adversarial Verification:**
   - Test forward migration, idempotent re-run, rollback/compatibility edge case, and full test suite (`> 0` green).
   - Run `ks-run gate --double-confirm` (check `[OVERWRITE RISK]` warnings carefully to ensure no unintended handler/test loss).

## Stop When
Zero stale callers remain, migration idempotency and rollback/edge probes pass, and `ks-run gate --double-confirm` emits `KS-GATE-PASS`.
