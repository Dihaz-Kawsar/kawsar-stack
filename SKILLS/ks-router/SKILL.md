---
id: ks-router
name: Kawsar-Stack Complete Asset Router
tier: core
description: Maps any task, domain, or stalled run to the exact Kawsar-Stack skill, pack, command, agent, or script (works with or without shell).
triggers: [help, router, which skill, find skill, lookup, index, stuck]
---

# Kawsar-Stack Router

## When to Use
At task start, before entering a new phase, or when a shell-less agent needs to locate Kawsar-Stack assets.

## Fast CLI Lookup (Preferred)
```bash
python3 "${KAWSAR_STACK_DIR:-.}/SCRIPTS/ks_lookup.py" "<your task or phase>"
python3 "${KAWSAR_STACK_DIR:-.}/SCRIPTS/ks_lookup.py" --detect-stack .
```

## Core Skills (`SKILLS/`) & Commands (`COMMANDS/`)
| Intent | Skill | Command |
|---|---|---|
| Default flagship orchestrator mode | `SKILLS/ks-core-mode/SKILL.md` | `/ks-mode` |
| Engineering principles & DRY rules | `SKILLS/ks-principles/SKILL.md` | `/ks-mode` |
| Ambiguous scope / prompt sharpening | `SKILLS/ks-sharpen/SKILL.md` | `/ks-plan` |
| Interfaces, types, module boundaries | `SKILLS/ks-blueprint/SKILL.md` | `/ks-plan` |
| Multi-step verified plan + critique | `SKILLS/ks-plan-loop/SKILL.md` | `/ks-plan` |
| Bug fix with failing behavioral test | `SKILLS/ks-tdd/SKILL.md` | `/ks-test` |
| Edit-verify loop + 3-perspective gate | `SKILLS/ks-verify-loop/SKILL.md` | `/ks-verify` |
| Same error failed twice (2-strike) | `SKILLS/ks-unstick/SKILL.md` | `/ks-build-fix` |
| Caller/state/boundary risk analysis | `SKILLS/ks-blast-radius/SKILL.md` | `/ks-verify` |
| Cold outsider or dual code review | `SKILLS/ks-review-loop/SKILL.md` | `/ks-review` / `/ks-dual-review` |
| DRY, comments, dead code, audit | `SKILLS/ks-quality-cleanup/SKILL.md` | `/ks-cleanup` |
| Parallel swarm, Best-of-N, eval loop | `SKILLS/ks-swarm-arena/SKILL.md` | `/ks-loop` |
| Git/PR lifecycle, CI watch, ship/ready | `SKILLS/ks-pr-ship/SKILL.md` | `/ks-ship` |
| Long-run ledger, handoff, catchup | `SKILLS/ks-context-ledger/SKILL.md` | `/ks-session` |
| Repeated mistakes → durable guardrails | `SKILLS/ks-lessons/SKILL.md` | `/ks-learn` |
| OWASP, auth, secrets, injection check | `SKILLS/ks-security-review/SKILL.md` | `/ks-verify` |
| Frontend UI creation & visual audit | `SKILLS/ks-frontend-design/SKILL.md` | `/ks-design` |
| Task/asset routing & stack help | `SKILLS/ks-router/SKILL.md` | `/ks-help` |
| Browser E2E & click-path QA | `SKILLS/ks-browser-qa/SKILL.md` | `/ks-test` |
| Codebase walkthrough, docs, unslop | `SKILLS/ks-writing-explain/SKILL.md` | `/ks-docs` |

## On-Demand Packs (`PACKS/`)
`lang-js-ts`, `lang-python`, `lang-systems`, `lang-jvm-mobile`, `lang-web-other`, `databases`, `devops-cloud`, `security-audit`, `ml-data`, `video-motion`, `performance`, `formal-verification`, `agent-engineering`, `research-docs`.

## Specialist Agents (`AGENTS/`) & Scripts (`SCRIPTS/`)
- **Core Agents:** `ks-architect-planner`, `ks-autonomous-worker`, `ks-code-reviewer`, `ks-comment-slop-auditor`, `ks-refactor-perf`, `ks-build-test-resolver`, `ks-security-auditor`, `ks-patch-judge`, `ks-adversarial-evaluator`, `ks-docs-maintainer`.
- **Stack Reviewers (`AGENTS/stack-reviewers/`):** `ks-reviewer-web-js`, `ks-reviewer-python`, `ks-reviewer-systems`, `ks-reviewer-jvm`, `ks-reviewer-mobile-dotnet`, `ks-reviewer-data-ai`.
- **Scripts (`SCRIPTS/`):** `ks_lookup.py`, `ks_dispatch.py`, `ks_install.py`, `submit_gate.py`, `lint_edit_check.py`, `filemap.py`, `watch_pr.py`, `codemaps.py`, `build_registry.py`, `validate_stack.py`.

## Stop When
Exact skill(s), pack(s), rule(s), or script(s) for the current phase are selected and read.
