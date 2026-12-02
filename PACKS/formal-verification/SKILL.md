---
id: pack-formal-verification
name: Formal Verification (TLA+ & Lean 4) Pack
tier: pack
description: Model-checking concurrency, retries, state machines, and protocol invariants with TLA+/TLC or Lean 4.
triggers: [formal verification, tla, lean, model check, state machine, concurrency proof]
---

# Formal Verification Pack

## When to Use
High-stakes state machines, distributed protocols, lock-free concurrency, or retry/recovery logic.
- **Prerequisite Check:** Confirm `java`/`tlc` or `lean`/`lake` is installed (`command -v`) before running formal checks; if absent, report clearly instead of simulating results.

## Steps
1. Model minimal state variables, next-state transitions, safety invariants (bad states never happen), and liveness properties (good states eventually happen under fairness).
2. Bound model parameters tightly first to avoid state-space explosion, then run (`tlc -workers auto <Spec>.tla` or `lake build`).
3. Inspect shortest counterexample traces, fix the model/protocol, and map every proven invariant directly to concrete code assertions/tests so model and implementation stay aligned.

## Anti-Patterns
- Unbounded integers/sets in TLC, leaving `sorry` or custom axioms unflagged in Lean 4, proving a toy model disconnected from real code.

## Verification & Stop When
TLC reports 0 invariant/deadlock violations (or `lake build` succeeds with zero `sorry`s) and code assertions match the model.
