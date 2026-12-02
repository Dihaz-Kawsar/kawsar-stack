---
id: pack-lang-python
name: Python, Django & FastAPI Pack
tier: pack
description: Modern Python 3.10+, venv/uv detection, pytest, Django, and FastAPI patterns and verification.
triggers: [python, django, fastapi, pytest, pydantic, ruff, mypy, uv, poetry]
---

# Python, Django & FastAPI Pack

## When to Use
Loaded on demand for Python, Django, or FastAPI repositories.

## Core Practices
- **Environment First:** Detect active venv/tool (`uv`, `poetry`, `.venv/bin/python`, `conda`, `which pytest`) before running commands; never install packages globally when a venv exists.
- **Modern Python:** Type annotations on public APIs, `pathlib.Path`, context managers, `subprocess.run([...], check=True)` with list args (no `shell=True`), guard against circular imports.
- **FastAPI:** Pydantic v2 boundary models, explicit async vs sync routes (never call blocking sync DB/HTTP inside `async def`), clean dependency injection & DB session teardown.
- **Django:** Prevent N+1 (`select_related`/`prefetch_related`), keep domain logic out of views, wrap multi-write mutations in `transaction.atomic()`, never interpolate raw SQL.
- **Pytest:** Use `tmp_path` and `monkeypatch` for clean isolation; verify `> 0` tests collected.

## Anti-Patterns
- Mutable defaults (`def f(x=[])`), bare `except:`, `pickle.loads` on untrusted data, leaving `__pycache__` or temp test files behind.

## Verification & Stop When
`lint_edit_check.py`, `ruff`/`mypy` (if installed), and `pytest -q` (`> 0` passed) succeed after final edit.
