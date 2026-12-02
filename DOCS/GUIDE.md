# Kawsar-Stack Complete Guide

A concise, practical handbook covering every `/ks-*` slash command, skill, pack, agent, rule, script, manifest, harness workflow, and context-management mechanism in **Kawsar-Stack**.

---

## 1. Flagship Default Mode: `/ks-mode`
Start any task with **`/ks-mode <your request>`** when you want Kawsar-Stack to orchestrate everything automatically:
- Loads `CORE/KS-SYSTEM.md`, `CORE/KS-MODES.md`, `SKILLS/ks-core-mode`, `SKILLS/ks-principles`, `SKILLS/ks-router`, `RULES/common.md`, and auto-detected repo `PACKS/` + `RULES/` + `AGENTS/stack-reviewers/`.
- Automatically runs `ks_lookup.py` before each new phase so the right skill/agent/script is always loaded.
- Enforces the 2-strike unstick rule, DRY/one-liner discipline, diff-filtered linting (`lint_edit_check.py`), and the two-stage outsider completion lock (`submit_gate.py --double-confirm`).

---

## 2. When to Use Which `/ks-*` Slash Command (All 16 Commands)

| Command | Flags | When to Use It |
|---|---|---|
| **`/ks-mode`** | `[<task>]` | **Default everyday entrypoint.** Automatically picks the right mode, skills, principles, rules, and gates for any task. |
| **`/ks-help`** | `[<task> \| --detect-stack \| --list]` | Ask which Kawsar-Stack skill/command/script fits a task, detect a repo's stack, or list all registered assets. |
| **`/ks-plan`** | `[--sharpen] [--blueprint] <task>` | Before coding a vague, greenfield, or multi-file change: sharpen scope, design minimal interfaces, and critique a 3–10 step plan. |
| **`/ks-implement`** | `[--tdd] <task or step>` | Implement a scoped feature or fix using repro-first, minimal-diff, verified steps. |
| **`/ks-design`** | `[--audit \| --build] <target>` | Build or visually audit frontend UIs with token-first craft, WCAG 2.2 AA accessibility, zero AI-slop defaults, and browser QA. |
| **`/ks-build-fix`** | `[--cmd <cmd>]` | Fix compile, typecheck, or lint failures one root cause at a time with the 2-strike unstick circuit breaker. |
| **`/ks-test`** | `[--tdd \| --e2e \| --target <path>]` | Write a true-red behavioral bug-fix test first (`--tdd`) or run localhost browser click-path QA (`--e2e`). |
| **`/ks-review`** | `[--base <b> \| --pr <n> \| --files <p>]` | Run a cold-outsider read-only code review (correctness, security, edge cases, missing features, DRYness). |
| **`/ks-dual-review`** | `[--rounds <1-3>] [--base <b>]` | High-stakes diffs: spawn 2 independent fresh reviewers + `ks-patch-judge` to eliminate single-reviewer sycophancy. |
| **`/ks-cleanup`** | `[--files <paths>]` | Strip narration comments, `@ts-ignore`/`noqa` workarounds, dead code, AI slop, and duplicated helpers without changing behavior. |
| **`/ks-verify`** | `[--security] [--blast-radius]` | Run the full 6-phase pre-ship verification ladder, optional security/blast-radius audits, and 3-perspective outsider gate. |
| **`/ks-loop`** | `[--mode swarm\|arena\|eval] [--n 3]` | Parallel disjoint file fan-out (`swarm`), Best-of-N isolated candidates + grafting (`arena`), or generator-evaluator loop (`eval`). |
| **`/ks-ship`** | `[--ready \| --merge \| --watch <pr> \| --revive <pr>]` | Open/update a concise PR, poll CI via `watch_pr.py`, audit stale PRs, or merge when explicitly authorized. |
| **`/ks-docs`** | `[--explain <target> \| --update \| --codemap]` | Strictly read-only codebase walkthrough (`--explain`), sync docs (`--update`), or generate a symbol codemap (`--codemap`). |
| **`/ks-session`** | `[--save \| --resume \| --catchup]` | Save/resume `<150`-line `PROGRESS.md` outside git at phase boundaries, or get a read-only `<100`-word live catchup. |
| **`/ks-learn`** | `[--reflect \| --correct]` | Turn repeated session mistakes (≥2) into durable repo guardrails (Structure → Types → Lint → Test → Docs) with mutation proof. |

Inspect or bundle any command for any harness:
```bash
python3 "$KAWSAR_STACK_DIR/SCRIPTS/ks_dispatch.py" <ks-command> --repo .
python3 "$KAWSAR_STACK_DIR/SCRIPTS/ks_dispatch.py" <ks-command> --repo . --bundle
```

---

## 3. Core Skills (`SKILLS/` — 20 Universal Skills)
- `ks-core-mode` — Default disciplined execution loop (discover → localize → repro → minimal fix → lint → double-confirm).
- `ks-router` — Complete task-to-asset routing map (works with or without shell).
- `ks-principles` — 21 engineering principles, DRY/one-liner smell tests, and type discipline.
- `ks-sharpen` — Deepen vague prompts with domain framing, obvious-feature checks, and autonomous defaults.
- `ks-blueprint` — Types/interfaces/boundaries first, comparing ≥2 minimal structural options before coding.
- `ks-plan-loop` — Dependency-ordered 3–10 step plan with per-step runnable checks and fresh critique.
- `ks-tdd` — True-red behavioral tests, minimal root-cause fix, sibling-bug scan, 2-strike unstick.
- `ks-verify-loop` — Narrow check loop, 6-phase pre-ship ladder, non-git hygiene, and 3-perspective outsider audit.
- `ks-blast-radius` — Beyond-grep impact analysis graded on a 5-level proof ladder (L1–L5).
- `ks-unstick` — 2-strike circuit breaker: revert debris, name shared hidden assumption, run 1-variable probe, pivot.
- `ks-review-loop` — Author + fresh-context reviewer convergence loop (and dual-reviewer anti-sycophancy).
- `ks-quality-cleanup` — Cross-file DRY scan, comment/suppression/dead-code cleanup, local production audit.
- `ks-swarm-arena` — Parallel disjoint `swarm`, Best-of-N `arena` + grafting, and generator-evaluator `eval` loop.
- `ks-pr-ship` — Concise PRs, `watch_pr.py` polling, adopt/revive stale PRs, untrusted-issue guard, ready vs merge boundary.
- `ks-context-ledger` — Externalized `PROGRESS.md` + `.ks-ledger.tsv` (outside git), phase-boundary handoff, read-only catchup.
- `ks-lessons` — Encode recurring mistakes at the highest structural layer with mutation-test proof.
- `ks-security-review` — OWASP, secrets, SQL/shell/XSS injection, path/SSRF/deserialization, authz, and supply-chain checks.
- `ks-frontend-design` — Anti-AI-slop UI creation, scoped tokens, WCAG 2.2 AA floor, responsive 390/768/1440px audit.
- `ks-browser-qa` — Localhost browser E2E, readiness polling, full click-path + reload persistence, zero console/network errors.
- `ks-writing-explain` — Citation-grounded codebase walkthroughs, Diátaxis writing, and AI-slop prose cleanup.

---

## 4. On-Demand Domain Packs (`PACKS/` — 14 Packs)
Loaded only when `--detect-stack` or `ks_lookup.py` matches:
`lang-js-ts` (TS/React/Vue/Next/NestJS/Node), `lang-python` (Python/venv/Django/FastAPI/pytest), `lang-systems` (Go/Rust/C++/C#/.NET), `lang-jvm-mobile` (Java/Spring/Quarkus/Kotlin/Swift/Flutter), `lang-web-other` (Laravel/Rails/Godot), `databases` (zero-downtime SQL/Postgres/Prisma/ClickHouse/Redis), `devops-cloud` (Docker/K8s/Terraform/CI/shell safety), `security-audit` (boundary hardening/tool-server pinning/CLI reverse eng), `ml-data` (PyTorch/RecSys leakage defense/hybrid extraction), `video-motion` (easing curves/match-cuts/Remotion/Manim/FFmpeg), `performance` (stack profilers/p50-p99/benchmark vetting), `formal-verification` (TLA+/Lean 4), `agent-engineering` (loop/schema/eval/skill design), `research-docs` (tool-agnostic OSINT/version-grounded research/living docs).

---

## 5. Specialist Agents (`AGENTS/` — 16 Fresh-Context Personas)
All agents emit `structured-verdict-v1` (`PASS|WARN|FAIL|BLOCKED`, verified `file:line`, `BLOCKER|SHOULD|NIT`) and degrade cleanly to a Cold Self-Audit in single-agent harnesses:
- **10 Core (`AGENTS/`):** `ks-architect-planner` (`read-only/reasoning`), `ks-autonomous-worker` (`read-write/balanced`), `ks-code-reviewer` (`read-only/reasoning`), `ks-comment-slop-auditor` (`read-only/fast`), `ks-refactor-perf` (`read-write/balanced`), `ks-build-test-resolver` (`read-write/balanced`), `ks-security-auditor` (`read-only/reasoning`), `ks-patch-judge` (`read-only/reasoning`), `ks-adversarial-evaluator` (`read-only/reasoning`), `ks-docs-maintainer` (`read-write/fast`).
- **6 Stack Reviewers (`AGENTS/stack-reviewers/`):** `ks-reviewer-web-js`, `ks-reviewer-python`, `ks-reviewer-systems`, `ks-reviewer-jvm`, `ks-reviewer-mobile-dotnet`, `ks-reviewer-data-ai`.

---

## 6. Rules (`RULES/` — 15 Files) & Manifests (`MANIFESTS/`)
- **`RULES/common.md`:** Prompt Defense Baseline, tool-failure/0-test false-green/truncation honesty, symptom-patch ban, DRY rules, security/testing discipline, and canonical `structured-verdict-v1`.
- **14 Language Rules (`RULES/<lang>.md`):** Concise non-negotiable footguns + verification commands for `typescript`, `python`, `golang`, `rust`, `java`, `kotlin`, `cpp`, `csharp`, `react`, `web`, `swift`, `dart`, `php`, `ruby`.
- **`MANIFESTS/`:**
  - `registry.json` *(auto-generated)* — Every asset's ID, kind, path, summary, lines, sha256, and tags.
  - `commands.json` *(auto-generated)* — Every `/ks-*` command's exact file dispatch bundle.
  - `triggers.json` — Keyword/intent routes into skills, packs, commands, agents, rules, and scripts.
  - `stack-mappings.json` — Repo file/extension fingerprints → matching rules, packs, and stack reviewers.
  - `tool-contract.json` — Abstract capabilities, tiers, and `structured-verdict-v1` schema.
  - `profiles/{lean,full}.json` & `schemas/*.json` — Core/full loading profiles and schemas.

---

## 7. Scripts (`SCRIPTS/` — 10 Zero-Dependency Python 3 Tools) & How They Work in Any Harness
Every script uses only Python 3 stdlib and runs from any target directory via `"${KAWSAR_STACK_DIR:-.}/SCRIPTS/<script>.py"`:
- `ks_lookup.py` — Pre-action search (`"<task>"`, `--detect-stack <dir>`, `--list`, `--json`); auto-outputs resolved absolute paths outside the stack root.
- `ks_dispatch.py` — Lists all 16 `/ks-*` commands, resolves exact file lists (`--repo .`), or outputs a ready-to-inject `--bundle` / `--json` for any harness.
- `ks_install.py` — Symlinks/copies commands, skills, packs, agents, rules, or git hooks into any harness directory, or prints a pre-filled system prompt (`--print-system-prompt`).
- `submit_gate.py` — Scans staged + unstaged + untracked changes for secrets (`file:line`), debug statements, scratch files, and cross-file duplicated helpers, and enforces the **two-stage `--double-confirm` completion lock** (Pass 1 records a SHA-256 fingerprint of the working tree and exits `3` with the 3-perspective outsider checklist; any edit resets the gate; Pass 2 exits `0` only on an identical clean pass).
- `lint_edit_check.py` — Diff-filtered syntax/lint checker (Python in-memory `compile()`, `ruff`/`flake8`, JSON, TOML, YAML, JS `node --check`, Go `gofmt`, Bash `bash -n`) without creating `__pycache__`.
- `filemap.py` — Line-numbered structural file viewer preserving multi-line Python signatures/docstrings and class methods while eliding long bodies (`--range`, `--max-lines`, `--max-bytes`).
- `watch_pr.py` — Bounded GitHub PR/CI/review poller handling both `CheckRun` and legacy `StatusContext`, `null` `reviewDecision`, and clean first-poll baselining.
- `codemaps.py` — Symbol-aware directory/module codemap generator.
- `build_registry.py` — Auto-generates and cross-validates `registry.json` & `commands.json` (`--check` for CI).
- `validate_stack.py` — Self-linter verifying zero forbidden traces, zero broken paths, valid frontmatter/JSON, fresh manifests, and clean Python/Bash syntax.
- `HOOKS/pre-commit` — Portable git hook physically blocking staged secrets/scratch files/syntax errors even if an agent skips the gate.

---

## 8. How Context Is Managed in Kawsar-Stack
Kawsar-Stack manages context through **6 concrete mechanisms** (without artificial token caps):
1. **Layered Progressive Disclosure:** Only `CORE/KS-SYSTEM.md` (+ `CORE/KS-MODES.md`) stays always-on. The 20 skills, 14 packs, 16 agents, and 15 rules stay on disk until queried via `ks_lookup.py` or dispatched via `/ks-*`.
2. **Structural File Elision (`SCRIPTS/filemap.py`):** Large source files are read as compact line-numbered maps that keep signatures, docstrings, and class structures visible while eliding long bodies (`--range START:END` fetches exact lines on demand).
3. **Bounded, Filtered Observations:** `KS-SYSTEM.md` enforces targeted reads, log filtering, `lint_edit_check.py` (showing *only* errors on newly edited lines), and explicit truncation honesty.
4. **Fresh-Context Isolation (`AGENTS/`):** Reviewers, evaluators, and patch judges run in clean isolated contexts receiving only the goal, raw diff, and 30 lines of surrounding context—preventing author-context drift and confirmation bias.
5. **Externalized Long-Run State (`SKILLS/ks-context-ledger`):** Multi-phase runs write `<150`-line `PROGRESS.md` handoffs and append-only `.ks-ledger.tsv` decision logs *outside* git (`/tmp/ks-session-<repo>/`) at clean phase boundaries so a fresh session can resume from verified live state (`git status`, `git diff --stat`, `git log -5`) with zero context rot.
6. **2-Strike Circuit Breaker (`SKILLS/ks-unstick`):** Stops repetitive error loops after 2 failed attempts so failing retries never fill the context window with noise.
