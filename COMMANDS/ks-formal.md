---
id: ks-formal
name: ks-formal
command: /ks-formal
description: Formally specify and model-check state machines, concurrency protocols, retries, and lock invariants via TLA+/TLC, Lean 4, or executable statecharts.
args: "<protocol, state machine, or concurrency invariant>"
core:
  - CORE/KS-SYSTEM.md
  - CORE/KS-MODES.md
skills:
  - SKILLS/ks-blueprint/SKILL.md
packs:
  - PACKS/formal-verification/SKILL.md
ks_agent: AGENTS/ks-architect-planner.md
subagents:
  - AGENTS/ks-adversarial-evaluator.md
rules:
  - RULES/common.md
scripts:
  - SCRIPTS/ks_lookup.py
  - SCRIPTS/filemap.py
  - SCRIPTS/submit_gate.py
auto_detect_stack: false
---

# /ks-formal

Model-check subtle concurrency, retry, lease/lock, idempotency, and state-machine invariants before bugs hit production.

## Steps
1. **Extract Real States & Invariants:**
   - Inspect target implementation (`ks-run filemap <file>`) and list exact states, transitions, actors, failure modes (crash, reorder, duplicate delivery, stale lease), safety invariants ("bad state never happens"), and liveness properties ("progress eventually happens").
2. **Author & Run Formal Model (`PACKS/formal-verification/SKILL.md`):**
   - Detect installed formal toolchains (`tlc` / `java` TLA+ tools, `lean`/`lake`, or Python/property-based model checker fallback).
   - Write the minimal faithful spec (TLA+ `.tla`/`.cfg`, Lean 4 `.lean`, or bounded state-space explorer + Mermaid `stateDiagram-v2`).
   - Run the model checker with bounded parameters; record exact states explored, distinct states, and depth (`measured`).
3. **Counterexample-to-Regression Replay:**
   - If a counterexample trace is found, translate it directly into a failing deterministic regression test in the repo's real test suite, fix the root-cause protocol invariant, re-run both the formal model and test suite (`> 0` passing), and pass `ks-run gate --double-confirm`.
   - If no formal binary (`tlc`/`lean`) is installed, run an executable bounded state-space property check in the host language and state the tool boundary honestly.

## Output
- Spec/model path, states explored & invariants checked (`measured`), counterexample regression tests (if any), and `KS-GATE-PASS` stamp (if files changed).

## Input
$ARGUMENTS
