# Changelog

## 0.2.0

- **Critical Runner & Security Fixes (`bin/`, `SCRIPTS/`, `HOOKS/`):**
  - Fixed global symlink no-op in `bin/ks-run.mjs` (`fs.realpathSync` comparison) so global `ks-run` symlinks execute reliably on Linux/macOS/Windows.
  - Blocked path traversal in `bin/ks-run.mjs` and `SCRIPTS/submit_gate.py:verify_citation`; switched non-git gate state to a `0o700` per-user private directory refusing symlinks; resolved git worktree/submodule dirs via `git rev-parse --git-dir`.
  - Eliminated shell/PowerShell interpolation injection in `bin/kawsar-stack.mjs` env writers; fixed Windows Node 20.12+/22+ `npm.cmd` `EINVAL`; added Windows PowerShell 5.1 profile sync; scoped legacy cleanup strictly to known Kawsar-Stack slugs.
  - Fixed `ks_lookup.py --detect-stack <DIR> "<query>" --json` dropping results, `ks-stop-hook.py` missing `--double-confirm`, `filemap.py` Rust lifetimes / Go backticks, `codemaps.py` broken symlinks, `media_verify.py` `"N/A"`/bool crashes, `watch_pr.py` draft/empty-check false-ready, and `lint_edit_check.py` timeouts/shebangs.
  - Hardened pure-Node fallbacks (`KAWSAR_FORCE_NO_PYTHON=1`) for `lookup --detect-stack/--list`, `dispatch --bundle`, and `gate` dirty-tree scans.
- **Anti-Fake Verification, Overwrite Guard & Zero Quoting Friction (`SCRIPTS/submit_gate.py`, `SCRIPTS/ui_audit.py`):**
  - Added `--audit -` (stdin heredoc) and `--audit-b64` with a pre-filled Pass 1 template, excluded explicit `--audit <path>` from tree fingerprints, fixed spaces/quotes in git filenames, and scanned exact staged blobs on `--staged`.
  - Expanded anti-fake-test blocking across **Python (AST), JS/TS, Go, and Rust** (zero-assertion tests, tautologies, newly added `.skip`/`@pytest.mark.skip`/`t.Skip`, `bun`/`deno`/`node --test`/`playwright` 0-test false-greens, and trivial no-op `--check-cmd`).
  - Added lazy truncation stub blocking (`// ... existing code ...`, `TODO: implement`, `todo!()`, `NotImplementedError`), `[OVERWRITE RISK]` deletion warnings, and automatic `ui_audit` execution on touched frontend files.
  - Fixed `SCRIPTS/ui_audit.py` failing inside `/build/` parent paths, added `.tsx`/`.jsx`/`.vue`/`.svelte` scanning, returned `N/A` on non-UI directories, removed the `css_lines > 1200` penalty, scoped canvas additive-glow checks to animated `requestAnimationFrame` canvases, and added WCAG/mobile checks (`<html lang>`, `user-scalable=no`, `outline: none`, `100dvh`, stock AI copy).
- **Two-Track Constitution, Visual Craft & Always-On `KS-CONCISE`:**
  - Upgraded `CORE/KS-SYSTEM.md`, `CORE/KS-MODES.md` (added `create` mode), and `RULES/common.md` with the **Two-Track Switch** (`Track A: FIX/REFACTOR` vs `Track B: CREATE/UI` experience-first with polish-before-gate), **6-Line Multi-Angle Pre-Execution Brief**, **Surgical-Edit Preservation Rule**, **Zero-Shell Inline Router**, and **Always-On `KS-CONCISE`** token discipline with strict non-compression boundaries (~38% lower always-on token footprint).
  - Upgraded `/ks-design` and `SKILLS/ks-frontend-design` to choose light vs dark aesthetics from the subject's world, run a 2-direction visual comparison, enforce >=65% focal stage dominance, and execute Creative Director browser polish before the completion gate.
- **5 New Slash Commands (25 Total), 4 New Skills, Fast Explorer & Harness Wiring:**
  - Added `/ks-build`, `/ks-migrate`, `/ks-formal`, `/ks-compress`, and `/ks-slides`.
  - Added `SKILLS/ks-token-saver`, `SKILLS/ks-product-craft`, `SKILLS/ks-safe-migration`, `SKILLS/ks-slide-craft`, `AGENTS/ks-fast-explorer.md` (citation-only parallel explorer), and `SCRIPTS/doc_compress_check.py` (`ks-run doc-compress`).
  - De-cluttered Antigravity (`~/.gemini/config/skills/` now receives ONLY the 25 clean `/ks-*` command-skills by default; opt-in `--all-skills`) and wired OpenCode always-on rules into `~/.config/opencode/opencode.json` `"instructions"`.
  - Added automated Hard-Penalizer torture tests (`TESTS/test_stack_penalizer.py` and `TESTS/test_cli_runner.mjs`) plus a CLI Verb Drift Gate in `SCRIPTS/validate_stack.py`, wired into `npm test` and cross-OS GitHub Actions CI.

## 0.1.1

- Fixed OpenCode slash-command crash (`agent:` frontmatter collision renamed to `ks_agent:` and compiled to harness-safe frontmatter).
- Fixed Antigravity 2.0 global discovery (`~/.gemini/config/skills/` for `/ks-*` slash commands and `~/.gemini/config/plugins/kawsar-stack/` for always-on rules, with legacy cleanup).
- Added automatic shell `PATH` and `KAWSAR_STACK_DIR` configuration on Linux, macOS, and Windows (cleaned up on `--uninstall`), plus improved 24-harness detection.
- Added `SCRIPTS/ui_audit.py` (`ks-run ui-audit`) and upgraded `/ks-design` & `ks-frontend-design` with focal stage dominance (>=65% viewport, no 3-column canvas squeezing), expressive typography, motion choreography, and canvas additive-glow VFX standards.
- Added mechanical fake/tautological unit-test detection, zero-assertion Python test blocking, and security-sink scanning to `SCRIPTS/submit_gate.py`.
- Added one-shot `ks-run lookup --detect-stack . "<task>"` to cut turn/token overhead and modernized remaining skills/agents/rules to `ks-run`.

## 0.1.0

Initial release of Kawsar-Stack with core instructions, 20 `/ks-*` slash commands, 23 core skills, 14 domain packs, 18 agents, language rules, anti-fake Python verification scripts, the `ks-run` cross-platform wrapper, and the Node.js CLI installer.
