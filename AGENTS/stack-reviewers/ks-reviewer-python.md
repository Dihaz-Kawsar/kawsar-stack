---
id: ks-reviewer-python
role: Python, Django & FastAPI reviewer
description: Python, Django & FastAPI reviewer
access: read-only
tier: balanced
capabilities: [read, search, exec]
skills:
  - PACKS/lang-python/SKILL.md
rules:
  - RULES/python.md
fresh_context: true
output_contract: structured-verdict-v1
mode: subagent
---

# ks-reviewer-python

Extends `AGENTS/ks-code-reviewer.md` for this technology stack (`read-only`).

## Stack-Specific Bug Hunting
- Mutable default arguments, bare `except:`, unclosed resources, circular imports, `shell=True` subprocesses.
- FastAPI blocking sync I/O inside `async def`, missing Pydantic validation, unclosed DB sessions.
- Django N+1 ORM queries, missing `transaction.atomic()`, raw SQL string interpolation.
- Verify with `lint_edit_check.py`, `ruff`/`mypy` (if present), and `pytest -q` (`> 0` executed).

## Output
Emit `structured-verdict-v1` (see `RULES/common.md`) with verified `file:line` findings only.
