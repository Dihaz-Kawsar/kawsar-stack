---
id: ks-token-saver
name: ks-token-saver
tier: core
description: Zero-quality-loss token compression for narration, read-only exploration, and deterministically validated markdown context compression.
triggers: [compress, token, concise, terse, context size, trim docs, save tokens, compact markdown]
---

# Token-Saver Discipline & Deterministic Markdown Compression

## When to Use
- Automatically active in `standard` mode via `CORE/KS-SYSTEM.md` (`KS-CONCISE`).
- Invoke explicitly via `/ks-compress` to switch output verbosity (`ultra | standard | off`) OR to compress long markdown context/memory/handoff files with deterministic verification (`SCRIPTS/doc_compress_check.py`).

## Mode Matrix
| Mode | Output Style | When to Use |
|---|---|---|
| `standard` (default) | Terse engineering prose, answer-first, silence between batched routine tool calls, changed lines + 1-2 context lines | Daily coding, reviews, debugging |
| `ultra` | Telegraphic fragments, bullets, `->` causal arrows, zero filler words | Token-constrained sessions, high-iteration loops |
| `off` | Full explanatory prose | Teaching, onboarding, or user request |

## Hard Payload Floor (NEVER Drop or Mutate)
- All code blocks, inline code spans, shell commands, flags, file paths, symbol names, numbers/units, and URLs verbatim.
- Shortest decisive error string (code + offending symbol/path).
- All logical negations and scope qualifiers (`not`, `never`, `no`, `only`, `except`, `unless`, `>=`, `<=`).
- Existing comments inside source code. Zero invented abbreviations.

## Strict Non-Compression Boundaries (Auto-Clarity Escape Hatch)
NEVER compress:
1. Production code quality, modular architecture, or explicit error handling.
2. UI visual craft, typography, animations, or feature completeness.
3. Edge-case / adversarial tests or `KS-GATE-PASS` verification evidence.
4. Security/CVE warnings, irreversible destructive confirmations, or user options/questions.
5. User-facing documentation, research reports, decision briefs, or READMEs unless explicitly asked to compress that file.

## Parallel Exploration Token Savings
- For broad Turn-1 repo searches, delegate to `AGENTS/ks-fast-explorer.md` (`read-only`, `fast`, returns ONLY `path:START-END  reason` lines) so bulk file reads stay outside the main context window.

## Safe Markdown File Compression Workflow (`/ks-compress <file.md>`)
1. **Secret Refusal:** Never compress `.env`, credentials, keys, or files containing `<!-- nocompress -->` markers (skip `<!-- nocompress -->` sections verbatim).
2. **Backup Outside Git:** Copy original to `/tmp/ks-compress-orig-<name>.md` (never leave `.bak` files inside the repo).
3. **Compress Prose Only:** Trim filler prose and redundant transitions while preserving YAML frontmatter, every heading, every fenced/indented code block, every inline backtick span, URL, file path, and number byte-exact.
4. **Deterministic Mechanical Check:** Run:
   ```bash
   ks-run doc-compress /tmp/ks-compress-orig-<name>.md <file.md>
   ```
   Accept ONLY if exit code is `0` (0 structural drifts, 0 dropped spans/numbers/URLs, net tokens decreased). Otherwise restore from backup and fix.
5. **Cleanup:** Remove the `/tmp` backup after verification and report exact token delta (`before -> after (-X%)`).

## Stop When
Requested verbosity mode is active, or compressed markdown passes `ks-run doc-compress` with exit `0` and verified net token savings.
