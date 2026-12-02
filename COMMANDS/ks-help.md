---
id: ks-help
name: ks-help
command: /ks-help
description: Route any task or stalled run to the exact Kawsar-Stack command, skill, pack, agent, rule, and script.
args: "[<task or question> | --detect-stack | --list]"
core:
  - CORE/KS-SYSTEM.md
skills:
  - SKILLS/ks-router/SKILL.md
ks_agent: AGENTS/ks-architect-planner.md
rules:
  - RULES/common.md
scripts:
  - SCRIPTS/ks_lookup.py
  - SCRIPTS/ks_dispatch.py
auto_detect_stack: true
stack_inject:
  - rules
---

# /ks-help

Route a task, question, or stalled session to the exact Kawsar-Stack slash command, skill, pack, agent, rule, and script.

## Steps
1. **Run deterministic lookup:**
   - `--list`: run `ks-run dispatch --list` to show all 20 `/ks-*` commands with measured token estimates.
   - `--detect-stack`: run `ks-run lookup --detect-stack .` to list matching language rules, packs, and stack reviewers for the current repo.
   - `<task or question>`: run `ks-run lookup "<task>"` and `ks-run dispatch <best-cmd> --repo . --tokens`.
2. **Present exact next action:**
   - Recommend 1 primary `/ks-*` command, exact files/packs returned (verified on disk — never guess paths), and the single next command to run.
   - If the user wants a full file-by-file map, point to `DOCS/INVENTORY.md`.

## Output
- Recommended `/ks-*` command, exact verified asset paths, token load, and immediate next step.

## Input
$ARGUMENTS
