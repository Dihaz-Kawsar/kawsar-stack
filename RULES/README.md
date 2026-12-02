# Kawsar-Stack Rules

Rules are loaded **on demand** by repository stack via `ks-run lookup --detect-stack .` and `MANIFESTS/stack-mappings.json`.

- `RULES/common.md`: Universal security, anti-hallucination, tool-failure honesty, DRY, symptom-patch ban, Prompt Defense Baseline, and `structured-verdict-v1`.
- `RULES/<language>.md`: Non-negotiable language footguns and verification commands (deep framework guides live in `PACKS/lang-*`).
