---
id: ks-compress
name: ks-compress
command: /ks-compress
description: Switch KS-CONCISE verbosity mode (ultra | standard | off) or run deterministically validated structural compression on markdown context/memory files.
args: "[ultra | standard | off | <markdown-file>]"
core:
  - CORE/KS-SYSTEM.md
skills:
  - SKILLS/ks-token-saver/SKILL.md
ks_agent: AGENTS/ks-docs-maintainer.md
rules:
  - RULES/common.md
scripts:
  - SCRIPTS/doc_compress_check.py
  - SCRIPTS/submit_gate.py
auto_detect_stack: false
---

# /ks-compress

Save context and output tokens cleanly with zero quality loss (`SKILLS/ks-token-saver/SKILL.md`).

## Steps
1. **Mode Switch (`ultra | standard | off`):**
   - If input is `ultra`, `standard`, or `off`, switch chat narration verbosity for the session while strictly enforcing the **Hard Payload Floor** and **Non-Compression Boundaries** (never degrade production code, UI visuals/motion, adversarial tests, security warnings, or user-facing reports). Confirm active mode in 1 line.
2. **Deterministic Markdown Compression (`<file.md>`):**
   - Refuse secret-like files (`.env`, credentials, keys) and preserve `<!-- nocompress -->` sections verbatim.
   - Copy original to `/tmp/ks-compress-orig-<basename>.md` (outside git).
   - Tighten prose filler while preserving YAML frontmatter, headings, fenced/indented code blocks, inline code spans, URLs, file paths, and numbers byte-exact.
   - Verify deterministically:
     ```bash
     ks-run doc-compress /tmp/ks-compress-orig-<basename>.md <file.md>
     ```
   - Accept ONLY on exit `0` (0 structural drifts + net token reduction). Restore from backup and fix if rejected. Remove `/tmp` backup afterward.
   - Pass `ks-run gate --double-confirm` if inside a git repo.

## Output
- Active verbosity mode, OR compressed file path + exact token delta (`before -> after (-X%)`) verified by `ks-run doc-compress`.

## Input
$ARGUMENTS
