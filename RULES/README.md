# Kawsar-Stack Rules

Rules are loaded **on demand** by repository stack via `python3 "${KAWSAR_STACK_DIR:-.}/SCRIPTS/ks_lookup.py" --detect-stack .` and `MANIFESTS/stack-mappings.json`.

- `RULES/common.md`: Universal security, anti-hallucination, tool-failure honesty, DRY, symptom-patch ban, Prompt Defense Baseline, and `structured-verdict-v1`.
- `RULES/<language>.md`: Non-negotiable language footguns and verification commands (deep framework guides live in `PACKS/lang-*`).
