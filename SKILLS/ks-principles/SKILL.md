---
id: ks-principles
name: Engineering Principles & Type Discipline
tier: core
description: 21 trigger-based engineering principles, anti-over-engineering smell tests, and language-agnostic type discipline.
triggers: [principles, architecture, design rules, dry, one-liner, types, clean code]
---

# Engineering Principles

## When to Use
Before designing, editing, or reviewing code to keep solutions minimal, root-cause clean, and DRY.

## Design & Code Craft (1–10)
1. **Subtract before you add:** Delete dead code and unused branches before introducing anything new.
2. **Search before writing (DRY):** Grep existing repo helpers first; never duplicate the same function across files.
3. **Concise idioms & anti-over-engineering:** Extract 1 shared helper for ≥2 real uses; use stdlib calls or one-liners for 1-off logic. Never create single-implementation wrapper classes, factories, or new modules for <30 lines of helper logic.
4. **Data shape first:** Nail data structures and state invariants before writing control flow.
5. **Model the domain:** Make illegal states unrepresentable; avoid boolean soup.
6. **Guards at boundaries:** Validate and parse untrusted input at system edges, then trust internal invariants.
7. **Minimize reader load:** Flat control flow, early returns, clear names; comment only *why*, never *what*.
8. **Idempotent operations:** Retrying a step must be safe and yield the same state.
9. **No shared mutable writers:** Separate state ownership before serializing shared state.
10. **Migrate callers, then delete legacy:** Never leave half-migrated compatibility shims behind.

## Debugging & Verification (11–17)
11. **Fix root causes:** Never patch symptoms (`if x is None: return`, `sleep()`, suppressions, weakened assertions).
12. **Attack the premise:** When stuck, find one observation that flips if your assumption is false.
13. **Prove it works:** Executed command output (`> 0` tests or real entrypoint run) beats reasoning every time.
14. **Sequence verifiable units:** Land small, independently testable increments.
15. **Test behavior, not implementation:** Assert observable outcomes through public entrypoints.
16. **Explain the number:** Before reporting any metric/benchmark, verify you measured the right work.
17. **Build the lever:** Automate repeated checks into scripts/lints instead of repeating manual steps.

## Process & Type Discipline (18–21)
18. **Guard context:** Use targeted reads and `${KAWSAR_STACK_DIR:-.}/SCRIPTS/filemap.py`.
19. **Never block on the human:** Proceed on reversible work; pause only on irreversible choices.
20. **Encode repeated lessons:** Convert recurring mistakes into types, lints, or tests—docs last.
21. **Type-system discipline:** Prefer tagged unions/sum types over optional-property bags, parse untrusted data at boundaries into typed structures, enforce exhaustive matching on variants, avoid unsafe casts/untyped escape hatches, and brand distinct primitive IDs where confusion causes bugs.

## Stop When
Every proposed edit passes: minimal diff, zero duplicated helpers, zero symptom patches, root cause fixed.
