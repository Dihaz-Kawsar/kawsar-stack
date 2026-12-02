---
id: pack-agent-engineering
name: Agent Harness, Eval & Skill Authoring Pack
tier: pack
description: Designing reliable agent loops, tool schemas, generator-evaluator separation, pass@k evals, and crisp operational skills.
triggers: [agent harness, eval, skill author, create skill, loop design, pass@k, tool schema]
---

# Agent Harness, Eval & Skill Authoring Pack

## When to Use
Building AI agent harnesses, tool schemas, evaluation suites, or authoring new Kawsar-Stack skills.

## Core Practices
- **Loop Design Check:** Enforce anti-spinning (2-strike circuit breaker), anti-Goodharting (separate evaluator from generator), bounded observations (`filemap.py` + output truncation), and clean-history error recovery.
- **Tool Schema Design:** Minimal unambiguous parameters, exact-match edit guards, actionable error messages, non-interactive shell env vars.
- **Eval Hygiene:** Measure both `pass@1` (reliability) and `pass@k` (capability); use deterministic graders where possible; keep held-out test cases strictly isolated from prompts (zero leakage).
- **Skill Authoring:** One workflow per skill, clear positive/negative triggers, operational rules (not generic tutorials), explicit `Stop when` cap, ≤180 lines.

## Anti-Patterns
- Self-grading loops (generator grading itself), bloated unfocused system prompts, unverified relative script paths.

## Verification & Stop When
For Kawsar-Stack edits, `python3 "${KAWSAR_STACK_DIR:-.}/SCRIPTS/build_registry.py"` and `validate_stack.py` exit `0`.
