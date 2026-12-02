---
id: ks-verify-loop
name: Verification Loop & Anti-Fake 3-Perspective Gate
tier: core
description: Tight edit-verify loop, 6-phase pre-ship ladder, non-git hygiene, and mechanically verified 3-perspective outsider audit.
triggers: [verify, check, build, lint, test, done, complete, submit]
---

# Verification Loop & Anti-Fake Gate

## When to Use
Every implementation turn and before declaring any task complete.

## Steps
1. **Narrow baseline:** Run the narrowest real check before editing.
2. **Edit -> Lint -> Re-run (2-Strike Cap):**
   - Make the smallest root-cause edit.
   - Run `ks-run lint --git-diff` (or `ks-run lint <files>` in non-git repos).
   - Re-run narrow check (`set -o pipefail`). Confirm exit `0` AND observed test count `> 0`.
   - After **2** failed fixes on the same check, STOP and escalate to `SKILLS/ks-unstick/SKILL.md`.
3. **6-Phase Pre-Ship Ladder:**
   1. Build / compile
   2. Typecheck
   3. Diff-filtered lint (`ks-run lint --git-diff`)
   4. Unit & integration tests (`> 0` executed)
   5. Real public-entrypoint runtime check + >=1 adversarial probe (empty/null/malformed/error/idempotent)
   6. Anti-fake completion gate: `ks-run gate --double-confirm` (Pass 1 records `FINGERPRINT` + `NONCE` + `[AUTO-CONTEXT]` rules/packs and exits `3`; Pass 2 requires `--check-cmd "<test>"` + diff-cited 3-persona `--audit-json` to emit `KS-GATE-PASS:<fp>:<nonce>` with exit `0`; in non-git repos pass `--files <modified_files...>`)
4. **Loop-Back & Anti-Punt Rule:** If ANY phase or persona finds a fixable local defect, missing requirement, or untested edge case, fix it now and re-run from Phase 1 after the final edit. Never punt fixable bugs into Open Risks.

## Stop When
All 6 phases, all 3 outsider perspectives, and `ks-run gate --double-confirm` (`KS-GATE-PASS`) succeed after the final edit.
