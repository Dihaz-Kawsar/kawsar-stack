---
id: ks-build
name: ks-build
command: /ks-build
description: Build a complete greenfield app, interactive tool, or full-stack feature using Track B experience-first product craft, studio visuals, and real browser QA.
args: "<app, tool, or feature to build>"
core:
  - CORE/KS-SYSTEM.md
  - CORE/KS-MODES.md
skills:
  - SKILLS/ks-product-craft/SKILL.md
  - SKILLS/ks-frontend-design/SKILL.md
  - SKILLS/ks-browser-qa/SKILL.md
ks_agent: AGENTS/ks-autonomous-worker.md
subagents:
  - AGENTS/ks-fast-explorer.md
  - AGENTS/ks-adversarial-evaluator.md
rules:
  - RULES/common.md
  - RULES/web.md
scripts:
  - SCRIPTS/ks_lookup.py
  - SCRIPTS/ui_audit.py
  - SCRIPTS/submit_gate.py
auto_detect_stack: true
stack_inject:
  - rules
  - packs
---

# /ks-build

Activate **Track B (`create` mode)** to build a complete, shippable, visually distinctive product or greenfield feature — never a barebones prototype.

## Steps
1. **Discover & Frame (1 call + 6-line brief):**
   - Run `ks-run lookup --detect-stack . "<task>"` if working inside an existing repo.
   - Write the 6-Line Multi-Angle Pre-Execution Brief: Track B goal, 3-5 obvious UX controls/states a real user expects, 2-way visual/architecture direction comparison, top 2 failure modes, preservation map, and exact proof command.
2. **Build Cohesively:**
   - Apply `SKILLS/ks-product-craft/SKILL.md` and `SKILLS/ks-frontend-design/SKILL.md`: choose light/dark palette and typography from the subject's world, give the primary stage >=65% desktop viewport width, build rich purposeful motion (`prefers-reduced-motion` guarded), and keep core logic cleanly decoupled from rendering.
   - Implement every requested and obvious control cleanly (keyboard shortcuts, reset/state controls, responsive layout, empty/error states). Zero placeholders or truncation stubs.
3. **Polish-Before-Gate Verification:**
   - Run `ks-run ui-audit .` on frontend targets and fix blockers/visual gaps.
   - Run real tests (`> 0` green) + >=1 adversarial probe.
   - Serve over `localhost`, verify click-paths and screenshots at 1440px + 390px in a real browser (0 console/page errors), complete **1 decisive visual & UX polish pass**, and stop temporary servers.
   - Finish with `ks-run gate --double-confirm` (Tier 2 Pass 2 via `--audit - <<'EOF'`).

## Output
- Changed paths, `ks-run ui-audit` score, real browser & test evidence, and `KS-GATE-PASS` stamp.

## Input
$ARGUMENTS
