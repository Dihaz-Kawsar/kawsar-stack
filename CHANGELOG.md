# Changelog

## 0.1.1

- Fixed OpenCode slash-command crash (`agent:` frontmatter collision renamed to `ks_agent:` and compiled to harness-safe frontmatter).
- Fixed Antigravity 2.0 global discovery (`~/.gemini/config/skills/` for `/ks-*` slash commands and `~/.gemini/config/plugins/kawsar-stack/` for always-on rules, with legacy cleanup).
- Added automatic shell `PATH` and `KAWSAR_STACK_DIR` configuration on Linux, macOS, and Windows (cleaned up on `--uninstall`), plus improved 24-harness detection.
- Added `SCRIPTS/ui_audit.py` (`ks-run ui-audit`) and upgraded `/ks-design` & `ks-frontend-design` with focal stage dominance (>=65% viewport, no 3-column canvas squeezing), expressive typography, motion choreography, and canvas additive-glow VFX standards.
- Added mechanical fake/tautological unit-test detection, zero-assertion Python test blocking, and security-sink scanning to `SCRIPTS/submit_gate.py`.
- Added one-shot `ks-run lookup --detect-stack . "<task>"` to cut turn/token overhead and modernized remaining skills/agents/rules to `ks-run`.

## 0.1.0

Initial release of Kawsar-Stack with core instructions, 20 `/ks-*` slash commands, 23 core skills, 14 domain packs, 18 agents, language rules, anti-fake Python verification scripts, the `ks-run` cross-platform wrapper, and the Node.js CLI installer.
