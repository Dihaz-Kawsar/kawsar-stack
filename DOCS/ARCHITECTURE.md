# Kawsar-Stack Architecture

## 1. Layered Progressive Disclosure & Two-Track Execution
Kawsar-Stack keeps always-on context lean (~1.6K tokens) while loading deep domain knowledge strictly on demand:
- **Layer 1 — Always-On (`AGENTS.md`, `CORE/`, `RULES/common.md`):** Two-Track Switch (`Track A: FIX/REFACTOR` vs `Track B: CREATE/UI`), 6-Line Multi-Angle Pre-Execution Brief, Surgical-Edit Preservation Rule, Always-On `KS-CONCISE`, and `CORE/KS-MODES.md` (`create`, `dev`, `research`, `review`).
- **Layer 2 — Machine Indexes (`MANIFESTS/`):** Auto-generated `registry.json` & `commands.json`, kind-validated `triggers.json`, `stack-mappings.json`, and `tool-contract.json`. Queried via `ks-run lookup --detect-stack . "<task>"` (never inlined raw into prompts).
- **Layer 3 — Core Skills (`SKILLS/`):** 27 focused workflow skills with explicit `Steps`, 2-strike circuit breakers, `Stop when` caps, and single-agent fallbacks.
- **Layer 4 — On-Demand Packs & Rules (`PACKS/`, `RULES/`):** 14 Domain Packs + `RULES/common.md` + 14 language rules loaded only when stack detection or lookup matches.
- **Layer 5 — Fresh-Context Specialists (`AGENTS/`):** 13 Core Specialists (including citation-only `ks-fast-explorer`) + 6 Stack Reviewers using abstract `tier: reasoning | balanced | fast`, `access: read-only | read-write`, and verified `output_contract` (`structured-verdict-v1` or `citation-list-v1`).
- **Layer 6 — Self-Contained Slash Commands (`COMMANDS/`):** 25 `/ks-*` commands (led by `/ks-mode` and `/ks-build`) with explicit file-dispatch frontmatter (`ks_agent:` avoids harness key collisions) and self-contained bodies.
- **Layer 7 — Mechanical Gates & Universal Adapters (`bin/`, `SCRIPTS/`, `HOOKS/`):** Zero-dependency Node.js CLI installer & symlink-safe `ks-run` wrapper + 13 stdlib Python 3 tools sharing `SCRIPTS/_common.py` + portable `HOOKS/pre-commit` & `HOOKS/ks-stop-hook.py`.

## 2. Universal Any-Harness Portability
- **24-Harness CLI Installer (`bin/kawsar-stack.mjs`):** SymLink (global `~/.kawsar-stack` store with Windows junctions) or Copy mode, clean 25-command Antigravity skills + plugin rules, OpenCode `opencode.json` `"instructions"` wiring, and injection-safe shell/PowerShell profile setup.
- **Zero-Config Runner (`bin/ks-run.mjs`):** Auto-resolves `./` -> `$KAWSAR_STACK_DIR` -> `~/.kawsar-stack` -> package root, probes Python 3.9+ safely, enforces `SCRIPTS/`/`HOOKS/` path containment, and provides pure-Node fallbacks for `lookup`, `dispatch`, and `gate` when Python is absent.
- **Non-Git & Single-Agent Harnesses:** `submit_gate.py` supports `--files` outside git and degrades cleanly; every multi-agent skill/command defines an explicit Cold Self-Audit fallback.

## 3. Canonical Contracts (`MANIFESTS/tool-contract.json`)
- **`structured-verdict-v1`:** `Verdict` (`PASS | WARN | FAIL | BLOCKED`), `Scope` (`measured`), `Findings` (`F1 [BLOCKER|SHOULD|NIT] file:line - verified claim -> fix`), `Checks Run`, `Open Risks` (external blockers only).
- **`citation-list-v1`:** `path/to/file.ext:START-END  <1-line reason>` (or `no relevant locations found`).
