---
id: ks-writing-explain
name: Technical Writing, Unslop & Codebase Explanation
tier: core
description: Citation-grounded codebase walkthroughs, Diataxis technical writing, and strict AI-slop prose cleanup.
triggers: [explain, walkthrough, docs, technical writing, unslop, prose, readme]
---

# Technical Writing, Unslop & Codebase Explanation

## When to Use
Explaining how/why code works (read-only), writing READMEs/RFCs/docs, or stripping AI-sounding prose.

## Steps
### Codebase Explanation (Read-Only)
1. Trace the actual runtime path with exact `file:line` citations (`measured`).
2. Check git history (`git log`/`git blame`, cap 3 searches) for *why*; strictly separate recorded history (`measured`) from deduction (`inferred`).
3. Explain architecture and data flow clearly—never dump a mechanical list of function names.

### Technical Writing & Unslop
1. Pick the right Diátaxis quadrant (Tutorial, How-To, Reference, Explanation) and write in direct Global English.
2. **Strip AI slop tells:** Delete inflated buzzwords ("delve", "tapestry", "leverage", "robust", "seamlessly", "game-changer"), "not just X, but Y", forced rule-of-three lists, excessive em-dashes, bold-lead-in spam, emojis, and throat-clearing intros.
3. Lead with the conclusion, concrete commands, and verified paths.

## Stop When
Every cited file path, symbol, and CLI flag is verified on disk and prose reads like a sharp human engineer wrote it.

## Rules
- Never invent CLI flags, file paths, or behavior not observed in the codebase.
