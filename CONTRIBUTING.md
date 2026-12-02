# Contributing

Bug reports and pull requests are welcome at https://github.com/Dihaz-Kawsar/kawsar-stack.

## Rules

- Keep stack files harness-agnostic. Editor and CLI path detection belongs only in `bin/kawsar-stack.mjs`.
- Keep zero external runtime dependencies (Node.js 18+ for `bin/`, Python 3.9+ stdlib for `SCRIPTS/`).
- Put shared Python helpers in `SCRIPTS/_common.py`.
- Keep slash commands lean and self-contained. Do not add large JSON manifests to command frontmatter.

## Checks before opening a PR

Run from the repo root:

```bash
python3 -B SCRIPTS/build_registry.py
npm test
npm pack --dry-run
```

If you changed files in `CORE/`, `SKILLS/`, `PACKS/`, `AGENTS/`, `COMMANDS/`, `RULES/`, or `SCRIPTS/`, include the updated `MANIFESTS/registry.json`, `MANIFESTS/commands.json`, and `DOCS/INVENTORY.md` in your commit.
