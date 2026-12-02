#!/usr/bin/env python3
"""Generate a compact symbol-aware repository codemap (stdlib Python 3)."""

from __future__ import annotations

import argparse
import ast
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import walk_repo  # noqa: E402

SYM_PATTERNS: dict[str, re.Pattern[str]] = {
    "js": re.compile(r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?(?:function|class|interface|type)\s+([A-Za-z_][A-Za-z0-9_]*)"),
    "go": re.compile(r"^(?:func\s+(?:\([^)]+\)\s*)?|type\s+)([A-Za-z_][A-Za-z0-9_]*)"),
    "rs": re.compile(r"^\s*(?:pub(?:\([^)]+\))?\s+)?(?:async\s+)?(?:fn|struct|enum|trait)\s+([A-Za-z_][A-Za-z0-9_]*)"),
    "jvm": re.compile(r"^\s*(?:public|protected|private)?\s*(?:abstract|final|data|sealed)?\s*(?:class|interface|enum|record|object)\s+([A-Za-z_][A-Za-z0-9_]*)"),
}


def extract_symbols(path: Path, limit: int = 8) -> list[str]:
    try:
        if not path.is_file() or path.stat().st_size > 250_000:
            return []
        src = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    ext = path.suffix.lower()
    syms: list[str] = []
    if ext == ".py":
        try:
            tree = ast.parse(src)
            for node in tree.body:
                if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                    if not node.name.startswith("_"):
                        syms.append(node.name)
        except SyntaxError:
            pass
    else:
        key = (
            "js" if ext in {".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx"} else
            "go" if ext == ".go" else
            "rs" if ext == ".rs" else
            "jvm" if ext in {".java", ".kt", ".cs", ".swift"} else
            None
        )
        if key:
            pat = SYM_PATTERNS[key]
            for line in src.splitlines():
                m = pat.match(line)
                if m and m.group(1) not in syms:
                    syms.append(m.group(1))
    return syms[:limit]


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate a compact symbol-aware codemap of a directory.")
    ap.add_argument("target", nargs="?", default=".", help="Directory to scan (default: .)")
    ap.add_argument("--out", help="Optional output markdown file path")
    args = ap.parse_args()

    root = Path(args.target).resolve()
    if not root.is_dir():
        print(f"ERROR: Not a directory: {root}", file=sys.stderr)
        return 2

    by_dir: dict[str, list[str]] = defaultdict(list)
    for p in walk_repo(root):
        rel = p.relative_to(root)
        parent = rel.parent.as_posix() if rel.parent != Path(".") else "."
        syms = extract_symbols(p)
        label = f"`{rel.name}` ({', '.join(syms)})" if syms else f"`{rel.name}`"
        by_dir[parent].append(label)

    lines = [f"# Codemap: {root.name}", "", f"Total directories: {len(by_dir)}", ""]
    for d in sorted(by_dir.keys()):
        items = by_dir[d]
        preview = "; ".join(items[:10]) + (f"; ... (+{len(items) - 10} more)" if len(items) > 10 else "")
        lines.append(f"- `{d}/` ({len(items)}): {preview}")

    output = "\n".join(lines) + "\n"
    if args.out:
        out_p = Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(output, encoding="utf-8")
        print(f"Wrote codemap to {out_p}")
    else:
        print(output, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
