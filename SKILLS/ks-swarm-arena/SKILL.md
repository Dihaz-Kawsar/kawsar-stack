---
id: ks-swarm-arena
name: Parallel Swarm, Best-of-N Arena & Eval Loop
tier: core
description: Disjoint parallel fan-out (swarm), Best-of-N isolated candidates + grafting (arena), and generator-evaluator loop (eval), with single-agent fallbacks.
triggers: [swarm, parallel, arena, best of n, fan out, worktree, candidates, eval loop]
---

# Parallel Swarm, Best-of-N Arena & Eval Loop

## When to Use
Wide audits/migrations (`swarm`), hard design/bug tasks (`arena`), or iterative build-grade loops (`eval`).

## Modes
### Mode A — Disjoint Swarm (`swarm`)
1. Partition work into strictly non-overlapping file/module slices with exact verification commands.
2. Dispatch workers in parallel (or execute slice-by-slice sequentially in single-agent harnesses).
3. Drain all workers, inspect every diff yourself, and run full verification.

### Mode B — Best-of-N Arena (`arena`)
1. Run `N` (default 3) isolated attempts on separate git worktrees/branches (or clean temp directories in non-git repos; sequentially with fresh context if single-agent) using identical briefs and a hidden 3–5 criterion rubric.
2. Run real checks on every candidate; discard non-running candidates immediately.
3. Have `AGENTS/ks-patch-judge.md` pick the strongest structural base by executed behavior + raw diff (+30 lines context) and graft only specific superior hunks.
4. **Cleanup:** Remove all temporary worktrees/branches before `submit_gate.py`, then re-run full verification.

### Mode C — Generator-Evaluator Loop (`eval`)
1. Generator (`AGENTS/ks-autonomous-worker.md`) implements against the spec.
2. Independent evaluator (`AGENTS/ks-adversarial-evaluator.md`, or Cold Self-Audit in single-agent harnesses) runs real probes and emits `structured-verdict-v1`.
3. Fix only confirmed blockers and re-evaluate (**max 3 cycles**).

## Stop When
All slices/candidates/eval cycles pass real checks and all temp worktrees are cleaned up (max 1 respawn per worker missing evidence).
