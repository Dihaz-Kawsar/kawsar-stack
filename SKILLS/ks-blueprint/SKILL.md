---
id: ks-blueprint
name: Architecture & Blueprint First
tier: core
description: Design types, interfaces, and module boundaries before writing code while avoiding speculative over-engineering.
triggers: [blueprint, architect, design, interfaces, types, module, adr]
---

# Architecture & Blueprint First

## When to Use
New features, multi-file refactors, or public API/module boundary changes.

## Steps
1. **Grep existing helpers & map repo first:** Run `python3 "${KAWSAR_STACK_DIR:-.}/SCRIPTS/codemaps.py" .` or search existing utilities so you extend existing modules instead of reinventing helpers.
2. **Compare ≥2 structural options:** Pick the option with the smallest public surface, fewest new files, and zero duplicated logic.
3. **Define data shapes & signatures first:** Specify exact types, error variants, and function signatures. Separate pure logic from I/O **only** where boundaries genuinely vary or need testing—never invent wrapper/adapter classes for simple single-implementation logic.
4. **Verify compilation of interfaces/stubs** before filling in bodies, then remove all stubs (`grep` for zero leftovers).
5. **Compact ADR (only when hard to reverse):** Context → Decision → Tradeoffs → Reversibility.

## Stop When
Interfaces compile cleanly, zero stubs remain, and every caller/boundary is accounted for (cap: 3 revisions before simplifying scope).

## Rules
- Do not create a new file when adding a clean helper to an existing module is simpler.
- Validate all external data at boundaries.
