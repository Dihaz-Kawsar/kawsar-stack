---
id: ks-design
name: ks-design
command: /ks-design
description: Build or visually audit frontend interfaces with intentional typography/layout, WCAG 2.2 AA accessibility, and live browser QA.
args: "[--audit | --build] <page or component>"
core:
  - CORE/KS-SYSTEM.md
skills:
  - SKILLS/ks-frontend-design/SKILL.md
  - SKILLS/ks-browser-qa/SKILL.md
ks_agent: AGENTS/ks-autonomous-worker.md
subagents:
  - AGENTS/stack-reviewers/ks-reviewer-web-js.md
rules:
  - RULES/common.md
  - RULES/web.md
  - RULES/react.md
  - RULES/typescript.md
scripts:
  - SCRIPTS/ks_lookup.py
  - SCRIPTS/lint_edit_check.py
  - SCRIPTS/submit_gate.py
auto_detect_stack: false
---

# /ks-design

Build or visually audit frontend UI with real visual craft, WCAG 2.2 AA accessibility, responsive states, and live browser verification.

## Steps
1. **Inspect existing design system & tokens:**
   - Read existing CSS/Tailwind tokens, layout primitives, typography, and sibling components before inventing new styles.
2. **Design & implement (`--build`, default) or audit (`--audit`, read-only):**
   - Ensure intentional hierarchy, responsive layout (desktop + mobile), keyboard navigation, visible focus rings, semantic landmarks, >=4.5:1 text contrast, and explicit empty/loading/error states.
   - Avoid generic AI templates, unrequested neon gradients, or placeholder copy.
3. **Live browser QA & syntax check:**
   - Start dev server if needed, verify rendered UI in a real browser (console errors = 0, failed network requests = 0, responsive viewport checks), and stop temporary servers afterward.
   - Run `ks-run lint --git-diff`, build/typecheck, and `ks-run gate --double-confirm` (if files were edited).

## Output
- Changed paths (or read-only audit findings in `structured-verdict-v1`), live browser QA checks observed, and `KS-GATE-PASS` stamp for edits.

## Input
$ARGUMENTS
