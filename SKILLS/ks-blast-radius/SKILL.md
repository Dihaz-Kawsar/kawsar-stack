---
id: ks-blast-radius
name: Blast Radius & Impact Analysis
tier: core
description: Trace callers, shared state, and external boundaries beyond grep using a 5-level proof ladder.
triggers: [blast radius, impact, risk, regression, callers, breaking change, legacy]
---

# Blast Radius & Impact Analysis

## When to Use
Before shipping changes to shared utilities, public APIs, schemas, concurrency, CLI contracts, or legacy codebases.

## Steps
1. **Scan repo conventions:** Match local idioms and invariants so edits don't cause style or contract drift.
2. **Trace beyond literal grep:** Check:
   - Direct/indirect callers, re-exports, and subclass overrides
   - Dynamic dispatch, reflection, config files, env vars, CLI flags, and exit codes
   - Shared state, caches, locks, async/teardown/retry timing
   - Serialized wire/DB/file formats and downstream tests
3. **Grade each risk on the 5-Level Proof Ladder:**
   - **L1:** Claim only (unacceptable for critical risks)
   - **L2:** Exact `file:line` citation (`measured`)
   - **L3:** Statically proven unreachable/invariant
   - **L4:** Verified by runnable script or test (`measured`)
   - **L5:** Reproduced in the running application (`measured`)
4. **Push cheap critical facts to L4+** and output a compact table: `Risk | Boundary | Proof L1-L5 | Evidence | Mitigation`.

## Stop When
Every critical risk is graded with evidence (read-only analysis; report breaks clearly before editing).
