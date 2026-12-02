---
id: ks-lessons
name: Lessons to Structural Guardrails
tier: core
description: Convert repeated mistakes (>=2) into durable repo-level enforcement (Structure -> Types -> Lint -> Test -> Docs) with mutation proof.
triggers: [lessons, reflect, correct, postmortem, guardrail, mistake, learn]
---

# Lessons to Structural Guardrails

## When to Use
After repeated agent mistakes (`--correct`) or end-of-session review (`--reflect`).

## Modes
- **`--reflect`:** Audit the session for top ≤3 failure classes occurring ≥2 times.
- **`--correct`:** Codify one specific recurring mistake flagged by the user.

## Steps
1. **Verify recurrence:** Require ≥2 concrete instances (or 1 severe user-flagged failure) before adding a guardrail—avoid bloating rules with one-off noise.
2. **Encode at the highest durable layer in the target repo (strict hierarchy):**
   1. **Structure / Architecture** (make the mistake impossible)
   2. **Types / Schemas** (compile-time rejection)
   3. **Lint / CI / Pre-commit / Script** (mechanical enforcement)
   4. **Automated Regression Test**
   5. **Docs / Rules / Skills** *(last resort only; prune obsolete prose when adding)*
3. **Mutation-prove the guardrail:** Temporarily re-introduce the past mistake, confirm the new check fails (`measured`), restore the fix, and confirm it passes.

## Stop When
Top ≤3 failure classes are encoded and mutation-verified.
