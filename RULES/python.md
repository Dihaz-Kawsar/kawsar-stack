---
id: rule-python
name: Python Rules
kind: rule
description: Non-negotiable engineering footguns and verification rules for Python.
---

# Python Rules

Extends `RULES/common.md`.

## Non-Negotiable Footguns
- Detect active venv/tool (`uv`/`poetry`/`.venv`) first; annotate public function signatures; use `pathlib.Path` and context managers.
- Ban mutable defaults (`def f(x=[])`), bare `except:`, `subprocess(..., shell=True)` on dynamic input, and `pickle.loads`/`yaml.load` without `SafeLoader`.
- Never pollute target repos with `__pycache__` or temp repro files.

## Verification
- `python3 "${KAWSAR_STACK_DIR:-.}/SCRIPTS/lint_edit_check.py" --git-diff` + `ruff`/`mypy` (if installed) + `pytest -q` (`> 0` executed).
