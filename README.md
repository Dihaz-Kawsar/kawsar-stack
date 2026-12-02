# Kawsar-Stack

Harness-agnostic operating rules, skills, 25 `/ks-*` slash commands, and anti-fake verification gates for AI coding agents. Zero external dependencies. Runs on Windows, macOS, and Linux across 24 coding harnesses.

[Install](#install) · [Workflow](#workflow) · [Commands](#slash-commands) · [Layout](#repository-layout) · [Full Inventory](./DOCS/INVENTORY.md) · [Handbook](./DOCS/GUIDE.md)

---

## Install

Requires Node.js 18+ (installer and `ks-run` wrapper) and Python 3.9+ (verification scripts; `ks-run` falls back to Node.js for `lookup`, `dispatch`, and basic `gate` when Python is absent).

```bash
# npm 12+ (git fetches are disabled by default in npm 12)
npm install -g --allow-git=all github:Dihaz-Kawsar/kawsar-stack && kawsar-stack

# npm 11 and earlier
npm install -g github:Dihaz-Kawsar/kawsar-stack && kawsar-stack
```

Running `kawsar-stack` detects fresh installs vs updates, scans for 24 AI harnesses, opens a picker with detected harnesses marked, wires shell `PATH`/`KAWSAR_STACK_DIR` safely, de-clutters Antigravity (25 clean `/ks-*` command-skills + plugin rules), wires OpenCode `opencode.json` instructions, and offers two install modes:

| Mode | Behavior | Updates |
|---|---|---|
| **SymLink** *(recommended)* | Syncs once to `~/.kawsar-stack` and links each chosen harness there (directory junctions on Windows, no admin required) | `kawsar-stack --update` refreshes every linked harness |
| **Harness-Specific (Copy)** | Copies files directly into each chosen harness's config directory | Independent copy per harness |

See [INSTALL.md](./INSTALL.md) for non-interactive flags (`--yes`, `--harnesses`, `--mode`, `--all-skills`, `--no-packs`, `--update`, `--uninstall`) and custom harness setup.

## Workflow

```text
Task -> ks-run lookup --detect-stack . "<task>" -> 6-Line Multi-Angle Brief
                                                        |
                  +-------------------------------------+-------------------------------------+
                  |                                                                           |
                  v                                                                           v
      Track A (FIX / REFACTOR)                                                   Track B (CREATE / UI)
      Repro -> Surgical Edit                                                     2-Way Direction -> Build Full UX
      Real Tests (>0) + Edge Probes                                              ui-audit + Browser QA + Polish Pass
                  |                                                                           |
                  +-------------------------------------+-------------------------------------+
                                                        v
                         ks-run gate --double-confirm (Tier 0 / Tier 1 / Tier 2)
                         |- Automated: diff-filtered lint, Py/JS/TS/Go/Rust fake-test blockers,
                         |             truncation/overwrite guards, secret/vuln sinks, auto ui-audit
                         |- Pass 1:    tree + untracked hash, nonce, heredoc template (exit 3)
                         '- Pass 2:    --check-cmd (>0 tests) + --audit - <<'EOF' -> KS-GATE-PASS (exit 0)
```

- **Two-Track Constitution (`CORE/KS-SYSTEM.md`):** Decouples surgical bug-fix minimalism (Track A) from experience-first greenfield/UI craft (Track B), preventing minimalism from suppressing visual richness, animations, or obvious UX controls.
- **Always-On `KS-CONCISE`:** Cuts routine narration and tool-call chatter while enforcing a hard payload floor and strict non-compression boundaries (never degrades production code, UI visuals, adversarial tests, security warnings, or user-facing reports).
- **Zero-Config Runner (`ks-run`):** Symlink-safe global runner resolving `./` -> `$KAWSAR_STACK_DIR` -> `~/.kawsar-stack`, enforcing script path containment, avoiding the Windows MS Store `python3.exe` stub, and falling back to pure Node.js when Python is absent.
- **Anti-Fake Completion Gate:** Blocks zero-assertion and tautological tests across Python, JS/TS, Go, and Rust, newly added test skips, lazy truncation stubs (`// ... existing code ...`, `todo!()`), and accidental overwrites (`[OVERWRITE RISK]`), while verifying real diff-cited 3-persona receipts via stdin heredoc (`--audit - <<'EOF'`).
- **Optional Hooks:** [HOOKS/pre-commit](./HOOKS/pre-commit) and [HOOKS/ks-stop-hook.py](./HOOKS/ks-stop-hook.py) guard commits and block unverified exits.

## Slash Commands

Start a session with `/ks-mode <task>` for automatic Track A/B routing and verification, `/ks-build <app>` for experience-first greenfield creation, or call a focused command directly:

| Command | Purpose |
|---|---|
| `/ks-mode` | Default orchestrator with Track A/B routing, auto-discovery, and anti-fake verification |
| `/ks-build` | Experience-first greenfield app and feature creation with studio visuals and browser QA |
| `/ks-design` | Build or visually audit frontend interfaces with subject-authentic art direction and polish |
| `/ks-slides` | Zero-dependency animated HTML presentation and pitch-deck generator with viewport-fit QA |
| `/ks-plan` | Clarify requirements, design minimal interfaces, and build an ordered step plan |
| `/ks-implement` | Scoped Track A feature or bug fix with repro-first surgical edits and optional `--tdd` |
| `/ks-migrate` | Repo-wide schema, database, or breaking API migration with 5-level caller tracing |
| `/ks-formal` | State-machine, concurrency, and protocol model-checking via TLA+/TLC or Lean 4 |
| `/ks-compress` | Switch `KS-CONCISE` verbosity (`ultra \| standard \| off`) or run verified markdown compression |
| `/ks-review` | Cold-outsider code review on a diff, branch, or PR (`structured-verdict-v1`) |
| `/ks-audit` | Read-only security, supply-chain, trust-boundary, and 5-level blast-radius audit |
| `/ks-verify` | Pre-ship verification ladder and mechanically verified 3-persona completion gate |

<details>
<summary>All 25 slash commands and measured context token sizes</summary>

| Command | Standalone (w/ Core) | `--no-core` | Summary |
|---|---:|---:|---|
| `/ks-audit` | ~4,180 tok | ~2,565 tok | Read-only security, supply-chain, and blast-radius audit |
| `/ks-build` | ~5,772 tok | ~3,726 tok | Experience-first greenfield app & feature creation with browser QA |
| `/ks-build-fix` | ~3,688 tok | ~2,073 tok | Fix build, type, lint, or test failures with 2-strike unstick |
| `/ks-cleanup` | ~3,167 tok | ~1,552 tok | Remove narration comments, dead code, suppressions, and duplicate helpers |
| `/ks-code2vid` | ~4,378 tok | ~2,763 tok | Codebase, diff, or changelog to storyboarded explainer video |
| `/ks-compress` | ~3,689 tok | ~2,074 tok | Toggle `KS-CONCISE` mode or run structurally verified markdown compression |
| `/ks-design` | ~5,538 tok | ~3,492 tok | Subject-authentic frontend craft, motion, WCAG 2.2 AA, and live browser QA |
| `/ks-docs` | ~3,061 tok | ~1,446 tok | Cited subsystem explanations, codemaps, and doc updates |
| `/ks-dual-review` | ~3,853 tok | ~2,238 tok | Two independent reviewers plus patch-judge reconciliation |
| `/ks-formal` | ~4,133 tok | ~2,087 tok | Formal state-machine and concurrency verification (TLA+/TLC, Lean 4) |
| `/ks-help` | ~3,633 tok | ~2,018 tok | Route any task to the right command, skill, pack, and rule |
| `/ks-implement` | ~3,835 tok | ~2,220 tok | Scoped Track A implementation with optional `--tdd` |
| `/ks-learn` | ~3,472 tok | ~1,857 tok | Turn repeated mistakes into durable tests, lint rules, or hooks |
| `/ks-loop` | ~3,860 tok | ~2,245 tok | Disjoint swarm, Best-of-N candidate arena, or generator-evaluator loop |
| `/ks-migrate` | ~4,753 tok | ~2,707 tok | Repo-wide schema, database, or breaking API migration with rollback safety |
| `/ks-mode` | ~4,386 tok | ~2,340 tok | Default full-stack Track A/B orchestrator mode |
| `/ks-perf` | ~3,834 tok | ~2,219 tok | Profile-first performance optimization and benchmark vetting |
| `/ks-plan` | ~3,949 tok | ~2,334 tok | Requirement sharpening, minimal blueprint, and step plan |
| `/ks-research` | ~4,067 tok | ~2,452 tok | Multi-source version-grounded technical research brief |
| `/ks-review` | ~3,787 tok | ~2,172 tok | Cold-outsider code review |
| `/ks-session` | ~3,192 tok | ~1,577 tok | Out-of-git handoff save/resume and live catchup |
| `/ks-ship` | ~3,315 tok | ~1,700 tok | PR creation, CI polling, revive, and merge guard |
| `/ks-slides` | ~5,762 tok | ~3,716 tok | Zero-dep animated HTML presentation/pitch deck with viewport-fit QA |
| `/ks-test` | ~3,711 tok | ~2,096 tok | Behavioral TDD or live browser E2E QA |
| `/ks-verify` | ~3,401 tok | ~1,786 tok | Pre-ship verification ladder and anti-fake completion gate |

Run `ks-run dispatch <command> --tokens` to inspect exact files and token counts, or see [DOCS/INVENTORY.md](./DOCS/INVENTORY.md).

</details>

## Repository Layout

| Folder | Contents |
|---|---|
| [`bin/`](./bin/) | Global installer (`kawsar-stack.mjs`) and symlink-safe zero-config runner (`ks-run.mjs`) |
| [`CORE/`](./CORE/) | Always-on Two-Track constitution (`KS-SYSTEM.md`) and 4 mode overlays (`KS-MODES.md`) |
| [`COMMANDS/`](./COMMANDS/) | 25 self-contained `/ks-*` slash commands |
| [`SKILLS/`](./SKILLS/) | 27 core & domain workflow skills (`ks-*/SKILL.md`) |
| [`PACKS/`](./PACKS/) | 14 on-demand domain and language packs |
| [`AGENTS/`](./AGENTS/) | 13 specialist agents (including citation-only `ks-fast-explorer`) and 6 stack reviewers |
| [`RULES/`](./RULES/) | Shared `common.md` plus 14 language rules |
| [`SCRIPTS/`](./SCRIPTS/) | 13 stdlib Python 3 tools (`ks_lookup`, `ks_dispatch`, `submit_gate`, `lint_edit_check`, `ui_audit`, `doc_compress_check`, `media_verify`, `filemap`, `codemaps`, `watch_pr`, `ks_install`, `build_registry`, `validate_stack`) |
| [`HOOKS/`](./HOOKS/) | Portable `pre-commit` and `ks-stop-hook.py` |
| [`MANIFESTS/`](./MANIFESTS/) | Machine-queried `registry.json`, `commands.json`, `triggers.json`, `stack-mappings.json`, and `tool-contract.json` |
| [`TESTS/`](./TESTS/) | Automated hard-penalizer security, anti-fake-test, fallback, and CLI test suites |
| [`DOCS/`](./DOCS/) | [Handbook](./DOCS/GUIDE.md), [Architecture](./DOCS/ARCHITECTURE.md), and [Complete File Inventory](./DOCS/INVENTORY.md) |

## CLI Reference

```bash
kawsar-stack                    # Interactive install, update, or reconfigure
kawsar-stack --update           # Update ~/.kawsar-stack and all installed harnesses
kawsar-stack --status           # Show install state and detected harnesses
kawsar-stack --yes              # Non-interactive SymLink install to detected harnesses
kawsar-stack --uninstall        # Remove all links, copies, shell env, and ~/.kawsar-stack

ks-run lookup --detect-stack . "<task>"  # Detect stack + route to exact rules, packs, and skills
ks-run dispatch --list                   # List all 25 commands with measured token counts
ks-run ui-audit .                        # Audit typography, motion, WCAG, and layout dominance
ks-run doc-compress orig.md comp.md      # Deterministically verify compressed markdown structure
ks-run gate --double-confirm             # Run the anti-fake pre-completion verification gate
```

## Contributing and License

See [CONTRIBUTING.md](./CONTRIBUTING.md) for guidelines and required checks.  
Licensed under the [MIT License](./LICENSE).
