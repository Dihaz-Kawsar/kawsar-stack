---
id: ks-loop
name: ks-loop
command: /ks-loop
description: Run parallel disjoint swarm workers, Best-of-N arena with patch judging, or generator-evaluator iteration loop.
args: "[--mode swarm|arena|eval] [--n 3] <task>"
core:
  - CORE/KS-SYSTEM.md
skills:
  - SKILLS/ks-swarm-arena/SKILL.md
  - SKILLS/ks-verify-loop/SKILL.md
ks_agent: AGENTS/ks-autonomous-worker.md
subagents:
  - AGENTS/ks-patch-judge.md
  - AGENTS/ks-adversarial-evaluator.md
rules:
  - RULES/common.md
scripts:
  - SCRIPTS/ks_lookup.py
  - SCRIPTS/lint_edit_check.py
  - SCRIPTS/submit_gate.py
auto_detect_stack: true
stack_inject:
  - rules
---

# /ks-loop

Orchestrate multi-agent execution (with clean sequential fallback in single-agent harnesses) and converge on one verified solution.

## Steps
1. **Select orchestration mode:**
   - `--mode swarm` (default for multi-part work): split into strictly disjoint file ownership slices; launch isolated workers (`AGENTS/ks-autonomous-worker.md`) and integrate diffs cleanly.
   - `--mode arena --n 3`: generate N candidate fixes for a hard bug/design, score with `AGENTS/ks-patch-judge.md` against runnable tests + diff minimality, and keep only the winning minimal patch.
   - `--mode eval`: alternate generator (`AGENTS/ks-autonomous-worker.md`) and independent adversarial evaluator (`AGENTS/ks-adversarial-evaluator.md`) until `PASS` (cap 3 rounds; 2-strike rule applies).
   - **Single-agent fallback:** If the harness cannot spawn subagents, execute disjoint slices or generator-vs-cold-evaluator passes sequentially with fresh `git diff` reads.
2. **Integrate & mechanically verify:**
   - Run full test suite (`> 0` tests) and `ks-run gate --double-confirm` (`KS-GATE-PASS`, includes diff-filtered lint).

## Output
- Selected mode, worker/candidate verdicts, final merged diff paths, green test output (`> 0` tests), and `KS-GATE-PASS` stamp.

## Input
$ARGUMENTS
