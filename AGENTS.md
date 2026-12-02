# Kawsar-Stack Agent Entrypoint

This file is the root entrypoint for any coding agent, IDE assistant, CLI harness, or custom loop using Kawsar-Stack.

## Core instructions

Read and follow `CORE/KS-SYSTEM.md` (and `CORE/KS-MODES.md` when switching between `create`, `dev`, `research`, and `review` modes).

## Zero-config tool runner

Run Kawsar-Stack tools from any repository with `ks-run <tool>` (auto-resolves `./` -> `$KAWSAR_STACK_DIR` -> `~/.kawsar-stack`, selects Python 3.9+ safely across Windows/macOS/Linux, and falls back to Node.js for `lookup`/`dispatch`/`gate` if Python is absent):

```bash
ks-run lookup --detect-stack . "<task or phase>"
ks-run ui-audit .
ks-run gate --double-confirm
```

If `ks-run` is not installed globally, invoke `python3 -B "$KAWSAR_STACK_DIR/SCRIPTS/<script>.py"` directly.

## Slash commands (25 commands)

Start with `/ks-mode <task>` for automatic Track A/B routing, discovery, and anti-fake 3-persona verification, or invoke a focused command directly:

`/ks-mode`, `/ks-help`, `/ks-build`, `/ks-plan`, `/ks-implement`, `/ks-design`, `/ks-slides`, `/ks-migrate`, `/ks-formal`, `/ks-compress`, `/ks-build-fix`, `/ks-test`, `/ks-review`, `/ks-dual-review`, `/ks-audit`, `/ks-perf`, `/ks-cleanup`, `/ks-verify`, `/ks-loop`, `/ks-ship`, `/ks-docs`, `/ks-research`, `/ks-code2vid`, `/ks-session`, `/ks-learn`

Inspect exact files and context token counts for any command:

```bash
ks-run dispatch --list
ks-run dispatch ks-mode --repo . --tokens
ks-run dispatch ks-mode --repo . --bundle
```

See `DOCS/INVENTORY.md` for a complete file-by-file description of every file in Kawsar-Stack.
