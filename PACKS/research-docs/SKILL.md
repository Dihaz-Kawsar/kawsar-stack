---
id: pack-research-docs
name: Evidence Research, OSINT & Living Docs Pack
tier: pack
description: Tool-agnostic deep research, sparse-clue OSINT triangulation, version-grounded docs, and living-docs governance.
triggers: [research, osint, literature review, scientific, living docs, citation]
---

# Evidence Research, OSINT & Living Docs Pack

## When to Use
Deep technical/scientific research, sparse-clue investigation, or structuring living repository documentation.

## Core Practices
- **Tool-Agnostic Search:** Use whatever web-search, fetch, or local-index tools the host harness provides; never assume a specific third-party search plugin or tool server.
- **Version Grounding:** Always check the target repo's installed library version (`package.json`, `pyproject.toml`, `Cargo.toml`) before applying external docs.
- **OSINT & Sparse-Clue Triangulation:** Corroborate claims across ≥2 independent primary sources; resolve contradictions explicitly by authority/date rather than blending them.
- **Strict Provenance:** Label direct primary quotes/URLs/code as `measured`, synthesis as `inferred`, and unverified gaps as `guessed`.
- **Living Docs Governance:** Maintain four clear roles—Constitution (invariants), Map (architecture), Status (active work), History (ADRs)—and delete stale docs instead of letting them rot.

## Anti-Patterns
- Citing unvisited URLs, mixing v1 and v2 API docs, presenting inference as primary fact.

## Verification & Stop When
Every factual claim has a primary citation or `file:line` anchor and contradictions/unknowns are explicitly listed.
