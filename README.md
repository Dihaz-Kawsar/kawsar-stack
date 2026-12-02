# Kawsar-Stack


Harness-agnostic operating rules, skills, `/ks-*` slash commands, and verification gates for AI coding agents. Zero external dependencies. Runs on Windows, macOS, and Linux across 24 coding harnesses.

[Install](#install) · [Workflow](#workflow) · [Commands](#slash-commands) · [Layout](#repository-layout) · [Full Inventory](./DOCS/INVENTORY.md) · [Handbook](./DOCS/GUIDE.md)

---

## Install

Requires Node.js 18+ (installer and `ks-run` wrapper) and Python 3.9+ (verification scripts; `ks-run` falls back to Node.js for `lookup`, `dispatch`, and basic `gate` when Python is unavailable).

```bash
# npm 12+ (git fetches are disabled by default in npm 12)
npm install -g --allow-git=all github:Dihaz-Kawsar/kawsar-stack && kawsar-stack

# npm 11 and earlier
npm install -g github:Dihaz-Kawsar/kawsar-stack && kawsar-stack
```

Running `kawsar-stack` detects fresh installs vs updates, scans for 24 AI harnesses, opens a picker with detected harnesses marked, and offers two install modes:

| Mode | Behavior | Updates |
|---|---|---|
| **SymLink** *(recommended)* | Syncs once to `~/.kawsar-stack` and links each chosen harness there (directory junctions on Windows, no admin required) | `kawsar-stack --update` refreshes every linked harness |
| **Harness-Specific (Copy)** | Copies files directly into each chosen harness's config directory | Independent copy per harness |

See [INSTALL.md](./INSTALL.md) for non-interactive flags (`--yes`, `--harnesses`, `--mode`, `--no-packs`, `--update`, `--uninstall`) and custom harness setup.

## Workflow

```text
Task -> ks-run lookup -> Pre-Edit Contract (<=4 lines)
                             |
                             v
           Minimal Edit -> ks-run lint --git-diff
                             |
                             v
        ks-run gate --double-confirm (Tier 0 / Tier 1 / Tier 2)
        |- Pass 1: tree + untracked hash, nonce, auto rules/packs (exit 3)
        |- Audit:  Test Engineer + QA/Product + Cold Reviewer + --check-cmd
        '- Pass 2: checks real file:line citations & >0 tests -> KS-GATE-PASS (exit 0)
```

- **Zero-config runner (`ks-run`):** Resolves `~/.kawsar-stack` automatically without manual shell exports, avoids the Windows MS Store `python3.exe` stub, and sets `UTF-8` and `PYTHONPATH`.
- **Self-contained commands:** Every `/ks-*` command runs at ~3.1K-4.5K tokens standalone (~1.5K-2.8K with `--no-core`) and works even in editors that strip YAML frontmatter.
- **Anti-fake completion gate:** Diff-computed risk tiers keep doc edits single-pass while requiring executed tests (`>0` tests) and diff-cited 3-persona audit receipts on real code changes.
- **Optional hooks:** [HOOKS/pre-commit](./HOOKS/pre-commit) and [HOOKS/ks-stop-hook.py](./HOOKS/ks-stop-hook.py) guard commits and block unverified exits.

## Slash Commands

Start a session with `/ks-mode <task>` for automatic discovery, root-cause edits, and 3-persona verification, or call a focused command:

| Command | Purpose |
|---|---|
| `/ks-mode` | Default end-to-end workflow with auto-discovery and anti-fake verification |
| `/ks-plan` | Clarify requirements, design minimal interfaces, and build an ordered step plan |
| `/ks-implement` | Scoped feature or bug fix with repro-first steps and optional `--tdd` |
| `/ks-review` | Cold-outsider code review on a diff, branch, or PR (`structured-verdict-v1`) |
| `/ks-audit` | Read-only security, supply-chain, trust-boundary, and 5-level blast-radius audit |
| `/ks-perf` | Profile-first latency, memory, and DB optimization with vetted A/B benchmarks |
| `/ks-research` | Version-grounded multi-source technical and codebase research brief |
| `/ks-code2vid` | Turn a repo, diff, PR, or changelog into a caption-verified explainer video |
| `/ks-verify` | 6-phase verification ladder and 3-persona completion gate |
| `/ks-ship` | Open, watch, revive, or ship a PR with clean verification gates |

<details>
<summary>All 20 slash commands and measured context token sizes</summary>

| Command | Standalone (w/ Core) | `--no-core` | Summary |
|---|---:|---:|---|
| `/ks-audit` | ~4,284 tok | ~2,667 tok | Read-only security, supply-chain, and blast-radius audit |
| `/ks-build-fix` | ~3,790 tok | ~2,173 tok | Fix build, type, lint, or test failures with 2-strike unstick |
| `/ks-cleanup` | ~3,263 tok | ~1,646 tok | Remove narration comments, dead code, suppressions, and duplicate helpers |
| `/ks-code2vid` | ~4,464 tok | ~2,847 tok | Codebase, diff, or changelog to storyboarded explainer video |
| `/ks-design` | ~4,249 tok | ~2,632 tok | Frontend craft, WCAG 2.2 AA accessibility, and live browser QA |
| `/ks-docs` | ~3,161 tok | ~1,544 tok | Cited subsystem explanations, codemaps, and doc updates |
| `/ks-dual-review` | ~3,949 tok | ~2,332 tok | Two independent reviewers plus patch-judge reconciliation |
| `/ks-help` | ~3,748 tok | ~2,131 tok | Route any task to the right command, skill, pack, and rule |
| `/ks-implement` | ~3,931 tok | ~2,314 tok | Scoped implementation with optional `--tdd` |
| `/ks-learn` | ~3,579 tok | ~1,962 tok | Turn repeated mistakes into durable tests, lint rules, or hooks |
| `/ks-loop` | ~3,944 tok | ~2,327 tok | Disjoint swarm, Best-of-N arena, or generator-evaluator loop |
| `/ks-mode` | ~4,557 tok | ~2,621 tok | Default full-stack orchestrator mode |
| `/ks-perf` | ~3,927 tok | ~2,310 tok | Profile-first performance optimization and benchmark vetting |
| `/ks-plan` | ~4,071 tok | ~2,454 tok | Requirement sharpening, minimal blueprint, and step plan |
| `/ks-research` | ~4,154 tok | ~2,537 tok | Multi-source version-grounded technical research brief |
| `/ks-review` | ~3,880 tok | ~2,263 tok | Cold-outsider code review |
| `/ks-session` | ~3,257 tok | ~1,640 tok | Out-of-git handoff save/resume and live catchup |
| `/ks-ship` | ~3,400 tok | ~1,783 tok | PR creation, CI polling, revive, and merge guard |
| `/ks-test` | ~3,778 tok | ~2,161 tok | Behavioral TDD or live browser E2E QA |
| `/ks-verify` | ~3,520 tok | ~1,903 tok | 6-phase verification ladder and anti-fake completion gate |

Run `ks-run dispatch <command> --tokens` to inspect exact files and token counts, or see [DOCS/INVENTORY.md](./DOCS/INVENTORY.md).

</details>

## Repository Layout

| Folder | Contents |
|---|---|
| [`bin/`](./bin/) | Global installer (`kawsar-stack.mjs`) and zero-config runner (`ks-run.mjs`) |
| [`CORE/`](./CORE/) | Always-on constitution (`KS-SYSTEM.md`) and mode overlays (`KS-MODES.md`) |
| [`COMMANDS/`](./COMMANDS/) | 20 self-contained `/ks-*` slash commands |
| [`SKILLS/`](./SKILLS/) | 23 core workflow skills (`ks-*/SKILL.md`) |
| [`PACKS/`](./PACKS/) | 14 on-demand domain and language packs |
| [`AGENTS/`](./AGENTS/) | 12 specialist agents and 6 stack reviewers |
| [`RULES/`](./RULES/) | Shared `common.md` plus 14 language rules |
| [`SCRIPTS/`](./SCRIPTS/) | 12 stdlib Python 3 tools (`ks_lookup`, `ks_dispatch`, `submit_gate`, `lint_edit_check`, `ui_audit`, `media_verify`, `filemap`, `codemaps`, `watch_pr`, `ks_install`, `build_registry`, `validate_stack`) |
| [`HOOKS/`](./HOOKS/) | Portable `pre-commit` and `ks-stop-hook.py` |
| [`MANIFESTS/`](./MANIFESTS/) | Machine-queried `registry.json`, `commands.json`, `triggers.json`, and `stack-mappings.json` |
| [`DOCS/`](./DOCS/) | [Handbook](./DOCS/GUIDE.md), [Architecture](./DOCS/ARCHITECTURE.md), and [Complete File Inventory](./DOCS/INVENTORY.md) |

## CLI Reference

```bash
kawsar-stack                    # Interactive install, update, or reconfigure
kawsar-stack --update           # Update ~/.kawsar-stack and all installed harnesses
kawsar-stack --status           # Show install state and detected harnesses
kawsar-stack --yes              # Non-interactive SymLink install to detected harnesses
kawsar-stack --uninstall        # Remove all links, copies, and ~/.kawsar-stack

ks-run lookup --detect-stack .  # Detect repo stack rules, packs, and reviewers
ks-run dispatch --list          # List all 20 commands with measured token counts
ks-run gate --double-confirm    # Run the anti-fake pre-completion verification gate
```

## Contributing and License

See [CONTRIBUTING.md](./CONTRIBUTING.md) for guidelines and required checks.  
Licensed under the [MIT License](./LICENSE).
