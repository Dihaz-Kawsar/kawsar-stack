---
id: ks-review-loop
name: Adversarial Code Review & Dual-Judge Loop
tier: core
description: Fresh-context (or single-agent cold) review loop with proof-only findings, structured-verdict-v1, and dual-reviewer anti-sycophancy.
triggers: [review, code review, interrogate, jury, dual review, pr review]
---

# Adversarial Code Review & Dual-Judge Loop

## When to Use
Before shipping significant diffs, or during `/ks-review` and `/ks-dual-review`.

## Steps
1. **Fresh-context reviewer (or single-agent fallback):**
   - If subagents are supported: spawn `AGENTS/ks-code-reviewer.md` (`fresh_context: true`, `read-only`) with only the goal, raw `git diff`, and 30 lines of surrounding context.
   - **Single-agent fallback:** Do NOT skip review. Re-read the raw diff (+30 surrounding lines) from scratch in a dedicated Cold Self-Audit pass against the exact rubric in `AGENTS/ks-code-reviewer.md`.
2. **Dual-reviewer mode (high-stakes):** Spawn 2 independent fresh reviewers with identical rubrics; both must pass (prevents single-reviewer sycophancy). Use `AGENTS/ks-patch-judge.md` to reconcile disputed blockers.
3. **Emit `structured-verdict-v1`** (defined in `RULES/common.md`):
   - Check correctness, silent failures, security, edge cases (Test Engineer), obvious missing features (QA/Product), and DRY/root-cause quality (Cold Reviewer).
   - Every finding: `F1 [BLOCKER|SHOULD|NIT] file:line — verified claim (measured) -> concrete fix`.
4. **Proof-Only & Rebuttal Rule:** Drop unproven speculation. An author cannot reject a `BLOCKER`/`SHOULD` without citing `file:line` or executed command proof.
5. **Fix & Re-review:** Fix confirmed blockers, re-run verification, and re-submit (**max 4 rounds** single review; **max 3 rounds** dual review).

## Stop When
Unanimous `PASS` (or nits-only) is reached, or the round cap completes.
