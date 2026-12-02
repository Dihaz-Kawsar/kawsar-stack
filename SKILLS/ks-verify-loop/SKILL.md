---
id: ks-verify-loop
name: ks-verify-loop
tier: core
description: Tight edit-verify loop, pre-ship verification ladder, non-git hygiene, and mechanically verified 3-perspective outsider audit.
triggers: [verify, check, build, lint, test, done, complete, submit]
---

# Verification Loop & Anti-Fake Gate

## When to Use
Every implementation turn and before declaring any task complete.

## Steps
1. **Narrow baseline:** Run the narrowest real check before editing.
2. **Edit -> Re-run (2-Strike Cap):**
   - Apply the surgical root-cause edit (or complete Track B feature + visual polish).
   - Re-run narrow check (`set -o pipefail`). Confirm exit `0` AND observed test count `> 0`.
   - After **2** failed fixes on the same check, STOP and escalate to `SKILLS/ks-unstick/SKILL.md`.
3. **Pre-Ship Verification Ladder:**
   1. Build / compile & typecheck
   2. Unit & integration tests (`> 0` executed)
   3. Real public-entrypoint runtime check + >=1 adversarial probe (empty/null/malformed/error/idempotent)
   4. Anti-fake completion gate (includes diff-filtered lint, multi-language fake-test blocking, overwrite/truncation guard, and auto `ui-audit`): `ks-run gate --double-confirm` (Pass 1 records `FINGERPRINT` + `NONCE` + `[AUTO-CONTEXT]` and exits `3`; Pass 2 takes `--check-cmd "<test>"` + diff-cited 3-persona `--audit - <<'EOF'` to emit `KS-GATE-PASS:<fp>:<nonce>` with exit `0`; non-git repos pass `--files <paths...>`)
4. **Loop-Back & Anti-Punt Rule:** Fix any local defect, missing requirement, or untested edge case immediately and re-run after the final edit. Never punt fixable bugs into Open Risks.

## Stop When
All ladder checks, all 3 outsider perspectives, and `ks-run gate --double-confirm` (`KS-GATE-PASS`) succeed after the final edit.
