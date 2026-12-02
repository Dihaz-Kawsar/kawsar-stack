---
id: ks-mode
name: ks-mode
command: /ks-mode
description: Default Kawsar-Stack orchestrator mode that automatically discovers rules/packs/skills, executes minimal root-cause edits, and enforces the anti-fake 3-persona gate.
args: "[<task or request>]"
core:
  - CORE/KS-SYSTEM.md
  - CORE/KS-MODES.md
skills:
  - SKILLS/ks-core-mode/SKILL.md
  - SKILLS/ks-verify-loop/SKILL.md
ks_agent: AGENTS/ks-autonomous-worker.md
subagents:
  - AGENTS/ks-code-reviewer.md
  - AGENTS/ks-adversarial-evaluator.md
rules:
  - RULES/common.md
scripts:
  - SCRIPTS/ks_lookup.py
  - SCRIPTS/ks_dispatch.py
  - SCRIPTS/filemap.py
  - SCRIPTS/lint_edit_check.py
  - SCRIPTS/submit_gate.py
auto_detect_stack: true
stack_inject:
  - rules
  - packs
  - agents
---

# /ks-mode

Default end-to-end execution mode. Automatically discovers the right rules, packs, and skills, prevents lazy symptom patches, and enforces the anti-fake 3-persona completion gate without waiting for the user to ask.

## Steps
1. **Single-turn auto-discovery:**
   - Run ONE combined command: `ks-run lookup --detect-stack . "<task>"`. Read returned rules, packs, or skills before editing.
   - If the task fits a focused workflow (`/ks-design`, `/ks-plan`, `/ks-review`, `/ks-audit`, `/ks-perf`, `/ks-research`, `/ks-code2vid`, `/ks-ship`), follow it directly.
2. **Pre-Edit Contract & Proportional Scope (<=4 lines before first edit):**
   - Verify `pwd`, active runtime/venv, and test runner. Batch independent file reads/edits in parallel.
   - State: (a) exact user requirements + implied edge cases, (b) root cause/invariant, (c) target files & existing helpers verified on disk (`ks-run filemap <file>` on large files), (d) exact proof command.
   - Keep code size proportional to the ask; on UI work, run `ks-run ui-audit .` and invest 60% of effort in focal visuals, typography, depth, and motion.
3. **Reproduce -> Minimal Root-Cause Edit -> Real Edge/Vulnerability Probes:**
   - Run narrowest baseline check first. Apply smallest DRY root-cause edit (ban `if x is None: return` hiding upstream bugs, empty `except:`/`catch {}`, `sleep()`, `# noqa`/`@ts-ignore`/`as any`, tautological/zero-assertion fake tests, duplicated helpers, `TODO`/stubs).
   - Test real behavior, failure/boundary holes, and security sinks (`eval`, `innerHTML`, `shell=True`, path traversal, malformed inputs) through the real public entrypoint (`exit 0` AND observed test count `> 0`).
   - **2-Strike Circuit Breaker:** After 2 failed fixes on the same check, STOP editing, revert messy partial edits, name the shared hidden assumption, and read `SKILLS/ks-unstick/SKILL.md`.
4. **Anti-Fake 3-Persona Completion Gate (Automatic — Includes Lint, Fake-Test & Security-Sink Scans):**
   - Run `ks-run gate --double-confirm` (in non-git repos pass `--files <modified_files...>`).
   - For Tier 2 changes: Pass 1 prints `FINGERPRINT`, `NONCE`, `[AUTO-CONTEXT]`, and any fake-test/security-sink findings, exiting `3`. Re-read `git diff` cold, audit as **Test Engineer**, **QA/Product Engineer**, and **Cold Code Reviewer**, fix any local defect (Anti-Punt Rule), then run Pass 2 with `--double-confirm --check-cmd "<test cmd>" --audit-json '<json>'` citing real changed `file:line` hunks to emit `KS-GATE-PASS:<fp>:<nonce>`.

## Output
- 1-line goal -> changed paths -> exact commands + observed exit codes/counts + `KS-GATE-PASS` stamp (or explicit `VERIFICATION_TIER`) -> external blockers only.

## Input
$ARGUMENTS
