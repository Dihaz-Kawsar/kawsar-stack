# Kawsar-Stack Portable Hooks

Kawsar-Stack avoids vendor-specific hook schemas and provides a single portable git `pre-commit` hook (`HOOKS/pre-commit`):

- **Inside Kawsar-Stack:** runs `build_registry.py --check`, `validate_stack.py`, and `submit_gate.py --staged --quick`.
- **In any target git repository:** runs `submit_gate.py --staged --quick` (catches staged secrets, debug prints, scratch files, and duplicated helpers) plus `lint_edit_check.py --git-diff --staged`.

## Setup in Target Repos
```bash
export KAWSAR_STACK_DIR="/abs/path/to/kawsar-stack"
ln -sf "$KAWSAR_STACK_DIR/HOOKS/pre-commit" .git/hooks/pre-commit
```
Symlinking allows `HOOKS/pre-commit` to locate Kawsar-Stack automatically even if `KAWSAR_STACK_DIR` is not exported in a GUI git client.
