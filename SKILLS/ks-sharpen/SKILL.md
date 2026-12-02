---
id: ks-sharpen
name: Prompt Sharpen & Reframe
tier: core
description: Deepen ambiguous tasks with domain-standard framing, obvious-feature checks, and verifiable acceptance criteria.
triggers: [sharpen, reframe, clarify, ambiguous, requirements, scope]
---

# Prompt Sharpen & Reframe

## When to Use
Before starting vague, under-specified, or high-leverage tasks.

## Steps
1. **Restate in ≤3 sentences:** Capture the user's real goal and success condition in plain language.
2. **Reframe with domain precision:** Name the exact engineering problem, invariants, and failure modes involved.
3. **Deepen, do not bloat:** Answer four questions grounded in actual repo files:
   - What would a senior domain expert check first?
   - What existing repo files/helpers are the raw material?
   - What obvious features, states, or error paths would a cold outsider expect?
   - What single runnable command through the public entrypoint proves completion?
4. **Surface forks or proceed:**
   - **Interactive mode:** Ask 1–2 concise questions ONLY for irreversible product/architecture forks.
   - **Autonomous / Benchmark mode:** Never stall waiting for user input—pick the strongest evidence-backed default, state the assumption explicitly (`inferred`), and proceed.

## Stop When
The task has a crisp goal, explicit non-goals, and at least one runnable acceptance check.

## Rules
- Never inflate a small task into an enterprise spec.
- Ground every claim in actual inspected files.
