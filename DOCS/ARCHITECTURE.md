# Kawsar-Stack Architecture

## 1. Layered Progressive Disclosure (No Artificial Token Caps)
Kawsar-Stack keeps instructions focused and modular without imposing arbitrary token ceilings:
- **Layer 1 — Always-On (`AGENTS.md`, `CORE/`):** `AGENTS.md` universal entrypoint + `CORE/KS-SYSTEM.md` + `CORE/KS-MODES.md`.
- **Layer 2 — Cross-Repo Index (`MANIFESTS/`):** Auto-generated `registry.json` & `commands.json`, kind-validated `triggers.json`, `stack-mappings.json`, and `tool-contract.json`. Queried via `python3 "${KAWSAR_STACK_DIR:-.}/SCRIPTS/ks_lookup.py"`.
- **Layer 3 — Core Skills (`SKILLS/`):** 20 universal workflow skills with explicit `Steps`, 2-strike circuit breakers, `Stop when` caps, and single-agent fallbacks.
- **Layer 4 — On-Demand Packs & Rules (`PACKS/`, `RULES/`):** 14 Domain Packs + `RULES/common.md` + 14 language rules loaded only when `--detect-stack`, `ks_lookup.py`, or `ks_dispatch.py` matches.
- **Layer 5 — Fresh-Context Specialists (`AGENTS/`):** 10 Core + 6 Stack Reviewers using abstract `tier: reasoning | balanced | fast`, `access: read-only | read-write`, and canonical `structured-verdict-v1`.
- **Layer 6 — Thin-Wrapper Commands (`COMMANDS/`):** 16 `/ks-*` slash commands (led by flagship `/ks-mode`) with explicit file-dispatch frontmatter (`core`, `skills`, `agents`, `rules`, `manifests`, `scripts`, `auto_detect_stack`) and single-agent fallback.
- **Layer 7 — Mechanical Gates & Universal Adapters (`SCRIPTS/`, `HOOKS/`):** 10 zero-dependency Python 3 tools sharing `SCRIPTS/_common.py` (including `ks_dispatch.py` and `ks_install.py`) plus portable `HOOKS/pre-commit`.

## 2. Universal Any-Harness Portability
- **File-Based Harnesses:** Install via `SCRIPTS/ks_install.py` (`--commands-dir`, `--skills-dir`, `--agents-dir`, `--rules-dir`, `--hook-repo`).
- **Programmatic / Custom API Loops:** Read `MANIFESTS/commands.json` + `MANIFESTS/registry.json`, or run `SCRIPTS/ks_dispatch.py <cmd> --repo . --json` / `--bundle`.
- **Non-Git / Benchmark Sandboxes:** `lint_edit_check.py` accepts explicit `<files>`, `submit_gate.py` degrades cleanly outside git, and `KS-SYSTEM.md` enforces `timeout`, non-interactive env vars, and zero temp-file leakage.
- **Single-Agent Harnesses:** Every multi-agent skill and command defines an explicit Cold Self-Audit fallback so harnesses without subagents never skip reviews or verification.

## 3. Canonical `structured-verdict-v1` Contract
All review, audit, and evaluation agents emit:
1. `Verdict`: `PASS | WARN | FAIL | BLOCKED`
2. `Scope`: exact inspected files, line ranges, and commands (`measured`)
3. `Findings`: `F1 [BLOCKER|SHOULD|NIT] file:line — verified claim (measured) -> concrete fix`
4. `Checks Run`: exact commands, exit codes, and observed output (explicitly flagging any truncation)
5. `Open Risks`: unverified items labeled `inferred` or `guessed`
