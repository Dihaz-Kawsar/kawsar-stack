# Kawsar-Stack Complete Guide

A practical handbook covering all **25 `/ks-*` slash commands**, **27 skills**, **14 domain packs**, **19 agents**, **15 rules**, **13 Python tools**, and **24-harness installation**.

---

## 1. Two-Track Operating Model (`/ks-mode` & `/ks-build`)
- **Track A (`FIX / REFACTOR / PERF`):** Repro first -> smallest root-cause edit -> real tests (`> 0`) + adversarial probes -> `ks-run gate --double-confirm`.
- **Track B (`CREATE / UI / FEATURE`):** Experience-first craft. Choose light/dark aesthetics from the subject's world, build complete obvious UX controls + dominant focal layout (>=65% stage) + motion choreography, verify with `ks-run ui-audit .` and a real browser (1440px + 390px) with 1 polish pass, and THEN run `ks-run gate --double-confirm`.
- **Always-On `KS-CONCISE`:** Cuts narration chatter without ever compressing production code quality, visual craft, adversarial tests, security warnings, or user-facing reports.

---

## 2. All 25 `/ks-*` Slash Commands

| Command | Flags | When to Use It |
|---|---|---|
| **`/ks-mode`** | `[<task>]` | Default orchestrator: selects Track A/B, auto-discovers stack assets, enforces anti-fake gate. |
| **`/ks-build`** | `<app or feature>` | Greenfield Track B experience-first product/app creation with studio visuals and live browser QA. |
| **`/ks-design`** | `[--audit \| --build] <target>` | Studio-grade UI creation or read-only visual audit with subject-authentic art direction and polish. |
| **`/ks-slides`** | `<topic or outline>` | Zero-dependency animated HTML presentation/pitch deck with strict 16:9 viewport-fit QA. |
| **`/ks-plan`** | `[--sharpen] [--blueprint] <task>` | Sharpen requirements, design minimal boundaries, and critique an ordered 3–10 step plan. |
| **`/ks-implement`** | `[--tdd] <task or step>` | Scoped Track A feature or bug fix with repro-first surgical edits and optional TDD. |
| **`/ks-migrate`** | `<migration target>` | Repo-wide schema, DB, dependency, or breaking API migration with 5-level caller tracing and cutover. |
| **`/ks-formal`** | `<protocol or invariant>` | State-machine, concurrency, lock, and retry formal verification via TLA+/TLC, Lean 4, or statecharts. |
| **`/ks-compress`** | `[ultra \| standard \| off \| <file.md>]` | Switch `KS-CONCISE` verbosity mode OR run deterministically verified markdown context compression. |
| **`/ks-build-fix`** | `[--cmd <cmd>]` | Fix compile, typecheck, lint, or test failures one root cause at a time with 2-strike unstick. |
| **`/ks-test`** | `[--tdd \| --e2e \| --target <path>]` | Write failing behavioral bug tests first (`--tdd`) or run localhost browser click-path QA (`--e2e`). |
| **`/ks-review`** | `[--base <b> \| --pr <n> \| --files <p>]` | Cold-outsider read-only code review (`structured-verdict-v1`). |
| **`/ks-dual-review`** | `[--rounds <1-3>] [--base <b>]` | Two independent fresh reviewers + `ks-patch-judge` reconciliation for high-stakes diffs. |
| **`/ks-audit`** | `[--scope <path>]` | Read-only adversarial security, supply-chain, trust-boundary, and 5-level blast-radius audit. |
| **`/ks-perf`** | `<bottleneck or query>` | Profile-first latency, memory, and DB optimization with identical-condition A/B benchmarks. |
| **`/ks-cleanup`** | `[--files <paths>]` | Strip AI slop, narration comments, suppressions, dead code, and duplicated helpers. |
| **`/ks-verify`** | `[--security] [--blast-radius]` | Pre-ship verification ladder and mechanically verified 3-perspective completion gate. |
| **`/ks-loop`** | `[--mode swarm\|arena\|eval] [--n 3]` | Disjoint parallel swarm, Best-of-N candidate arena + grafting, or generator-evaluator loop. |
| **`/ks-ship`** | `[--ready \| --merge \| --watch <pr> \| --revive <pr>]` | Open concise PRs, poll CI via `watch_pr.py`, revive stale PRs, enforce ready vs merge boundary. |
| **`/ks-docs`** | `[--explain <target> \| --update \| --codemap]` | Cited read-only subsystem walkthroughs, doc sync, or symbol codemaps. |
| **`/ks-research`** | `<topic or question>` | Multi-source version-grounded technical/literature/codebase research brief. |
| **`/ks-code2vid`** | `<repo, diff, or PR>` | Turn any repo, diff, PR, or changelog into a storyboarded, caption-verified explainer video. |
| **`/ks-session`** | `[--save \| --resume \| --catchup]` | Externalized `<150`-line `PROGRESS.md` handoff outside git and live read-only catchup. |
| **`/ks-learn`** | `[--reflect \| --correct]` | Convert repeated mistakes (>=2) into durable repo guardrails with mutation proof. |
| **`/ks-help`** | `[<task> \| --detect-stack \| --list]` | Route any task or stalled run to the exact command, skill, pack, rule, and script. |

Inspect or bundle any command via `ks-run`:
```bash
ks-run dispatch --list
ks-run dispatch ks-build --repo . --tokens
ks-run dispatch ks-build --repo . --bundle
```

---

## 3. Core Tools (`SCRIPTS/` — 13 Zero-Dependency Python 3 Tools)
Invoke from any directory via `ks-run <tool> [args...]`:
- `lookup` (`ks_lookup.py`) — Single-turn `--detect-stack . "<task>"` search across registry, triggers, and stack mappings.
- `dispatch` (`ks_dispatch.py`) — List commands, inspect token budgets, or bundle files for custom harnesses.
- `gate` (`submit_gate.py`) — Diff-computed Tier 0/1/2 completion gate: diff-filtered lint, multi-language fake-test blocking (Python/JS/TS/Go/Rust), lazy-truncation stub blocking, `[OVERWRITE RISK]` warnings, auto `ui-audit`, `--check-cmd` execution, and 3-persona `--audit - <<'EOF'` receipt verification.
- `lint` (`lint_edit_check.py`) — Standalone diff-filtered syntax/lint checker.
- `ui-audit` (`ui_audit.py`) — Static typography, motion, responsive, WCAG, and layout dominance auditor for HTML/CSS/TSX/JSX/Vue/Svelte.
- `doc-compress` (`doc_compress_check.py`) — Deterministic structural validator for compressed markdown docs (frontmatter, headings, code blocks, inline spans, URLs, paths, numbers, secret refusal, net token delta).
- `filemap` (`filemap.py`) — Compact line-numbered structural outline for large source files.
- `codemaps` (`codemaps.py`) — Symbol-aware directory/module codemap generator.
- `watch-pr` (`watch_pr.py`) — Bounded GitHub PR/CI/review poller handling drafts, `BLOCKED`/`UNSTABLE`, CheckRuns, and StatusContexts.
- `media-verify` (`media_verify.py`) — Caption timing, `ffprobe` codec/AV sync, and keyframe verification for `/ks-code2vid`.
- `install` (`ks_install.py`) — Low-level custom-directory installer and system-prompt exporter.
- `build-registry` (`build_registry.py`) & `validate` (`validate_stack.py`) — Manifest generator, zero-trace scanner, and CLI Verb Drift Gate.

---

## 4. Context & Verification Architecture
1. **Lean Always-On Constitution:** `CORE/KS-SYSTEM.md` + `CORE/KS-MODES.md` + `RULES/common.md` (~1.6K tokens total).
2. **Clean Harness Discovery:** Antigravity loads 25 clean `/ks-*` command-skills + plugin rules; OpenCode wires `opencode-rules.md` into `opencode.json` `"instructions"`.
3. **Citation-Only Exploration:** `AGENTS/ks-fast-explorer.md` isolates bulk repo search and returns only `path:START-END  reason` lines.
4. **Structural Elision & Compression:** `ks-run filemap` elides large function bodies; `/ks-compress` + `ks-run doc-compress` safely shrinks long context docs.
5. **Externalized Long-Run State:** `/ks-session` stores `PROGRESS.md` outside git so handoffs never collide with `submit_gate.py`.
6. **Hardened CI Penalizer Suite (`TESTS/`):** `npm test` runs syntax checks, manifest freshness, stack validation, and adversarial security/anti-fake-test/CLI torture tests across Ubuntu, macOS, and Windows.
