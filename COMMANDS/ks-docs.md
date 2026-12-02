---
id: ks-docs
name: ks-docs
command: /ks-docs
description: Explain a subsystem with file:line citations (read-only) or update READMEs, ADRs, and codemaps.
args: "[--explain <target> | --update | --codemap]"
core:
  - CORE/KS-SYSTEM.md
skills:
  - SKILLS/ks-writing-explain/SKILL.md
ks_agent: AGENTS/ks-docs-maintainer.md
rules:
  - RULES/common.md
scripts:
  - SCRIPTS/codemaps.py
  - SCRIPTS/filemap.py
auto_detect_stack: false
---

# /ks-docs

Explain code accurately with `file:line` citations or update repository documentation in plain, direct engineering prose.

## Steps
1. **Mode dispatch:**
   - `--explain <target>` (read-only): read exact target files and callers (`ks-run filemap <file>` on large files), trace data flow, and explain with verified `file:line` citations (zero repo edits).
   - `--codemap`: run `ks-run codemaps .` and summarize modules, public symbols, and boundaries.
   - `--update`: update README/docs/ADRs to match real code on disk (never invent flags, endpoints, or behavior).
2. **Verify accuracy:**
   - Check every cited file path, flag, and command exists on disk (`measured`).
   - If files were modified, run `ks-run gate --double-confirm` (Tier 0 docs pass is single-pass).

## Output
- Cited explanation, codemap, or updated doc paths with verified accuracy checks.

## Input
$ARGUMENTS
