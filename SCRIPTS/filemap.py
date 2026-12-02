#!/usr/bin/env python3
"""Structure-preserving filemap viewer: preserves signatures, docstrings, and class methods while eliding long bodies."""

from __future__ import annotations

import argparse
import ast
import re
import sys
from pathlib import Path

BRACED_EXTS = {
    ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".mts", ".cts",
    ".go", ".rs", ".java", ".kt", ".c", ".cc", ".cpp", ".cxx",
    ".h", ".hpp", ".cs", ".swift", ".php", ".dart", ".scala", ".zig",
}
CONTAINER_RE = re.compile(
    r"\b(?:class|interface|struct|enum|impl|trait|namespace|module|mod|object|protocol|extension)\b"
)


def strip_strings_and_comments(
    line: str,
    in_block_comment: bool,
    in_raw_backtick: bool = False,
    ext: str = "",
) -> tuple[str, bool, bool]:
    out: list[str] = []
    i, n = 0, len(line)
    quote: str | None = None
    is_rust = ext == ".rs"
    is_go = ext == ".go"
    while i < n:
        if in_block_comment:
            if line[i : i + 2] == "*/":
                in_block_comment = False
                i += 2
            else:
                i += 1
            continue
        if in_raw_backtick:
            if line[i] == "`":
                in_raw_backtick = False
            i += 1
            continue
        ch = line[i]
        if quote:
            if ch == "\\" and quote != "`" and i + 1 < n:
                i += 2
            elif ch == quote:
                quote = None
                i += 1
            else:
                i += 1
            continue
        if line[i : i + 2] == "//":
            break
        if line[i : i + 2] == "/*":
            in_block_comment = True
            i += 2
            continue
        if ch == "`" and is_go:
            in_raw_backtick = True
            i += 1
            continue
        if ch == "'" and is_rust:
            # Distinguish Rust char literals ('a', '\n') from lifetimes ('a, 'static, '_)
            if i + 2 < n and line[i + 1] != "\\" and line[i + 2] == "'":
                i += 3
                continue
            if i + 3 < n and line[i + 1] == "\\" and line[i + 3] == "'":
                i += 4
                continue
            out.append(ch)
            i += 1
            continue
        if ch in {'"', "'", "`"}:
            quote = ch
            i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out), in_block_comment, in_raw_backtick


def elide_python(lines: list[str], min_body: int) -> list[str]:
    try:
        tree = ast.parse("\n".join(lines))
    except SyntaxError:
        return [f"{i + 1:5d} | {ln}" for i, ln in enumerate(lines)]

    skip_ranges: list[tuple[int, int]] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.body:
            body_nodes = node.body
            first = body_nodes[0]
            if (
                isinstance(first, ast.Expr)
                and isinstance(first.value, ast.Constant)
                and isinstance(first.value.value, str)
                and len(body_nodes) > 1
            ):
                body_start = body_nodes[1].lineno
            else:
                body_start = first.lineno
            end = getattr(node, "end_lineno", body_start)
            if end - body_start + 1 >= min_body:
                skip_ranges.append((body_start, end))

    skip_ranges.sort()
    merged: list[tuple[int, int]] = []
    for s, e in skip_ranges:
        if merged and s <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))

    out: list[str] = []
    idx, r_idx, total = 1, 0, len(lines)
    while idx <= total:
        if r_idx < len(merged) and idx == merged[r_idx][0]:
            s, e = merged[r_idx]
            out.append(f"      | ... elided lines {s}-{e} ({e - s + 1} lines) ...")
            idx = e + 1
            r_idx += 1
        else:
            out.append(f"{idx:5d} | {lines[idx - 1]}")
            idx += 1
    return out


def elide_braced(lines: list[str], min_body: int, ext: str = "") -> list[str]:
    cleaned: list[str] = []
    in_bc = False
    in_raw = False
    for ln in lines:
        c, in_bc, in_raw = strip_strings_and_comments(ln, in_bc, in_raw, ext=ext)
        cleaned.append(c)

    out: list[str] = []
    i, n = 0, len(lines)
    while i < n:
        out.append(f"{i + 1:5d} | {lines[i]}")
        c_line = cleaned[i].rstrip()
        if c_line.endswith("{") and not CONTAINER_RE.search(c_line):
            depth = c_line.count("{") - c_line.count("}")
            j = i + 1
            while j < n and depth > 0:
                depth += cleaned[j].count("{") - cleaned[j].count("}")
                j += 1
            body_len = (j - 1) - (i + 1)
            if depth == 0 and body_len >= min_body:
                out.append(f"      | ... elided lines {i + 2}-{j - 1} ({body_len} lines) ...")
                out.append(f"{j:5d} | {lines[j - 1]}")
                i = j
                continue
        i += 1
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="View a file as a compact line-numbered structural map.")
    ap.add_argument("file", help="Path to source file")
    ap.add_argument("--min-body", type=int, default=12, help="Minimum body lines to elide (default: 12)")
    ap.add_argument("--range", dest="line_range", help="Exact line range START:END (no elision)")
    ap.add_argument("--max-lines", type=int, default=400, help="Max output lines (default: 400)")
    ap.add_argument("--max-bytes", type=int, default=30000, help="Max output bytes (default: 30000)")
    args = ap.parse_args()

    p = Path(args.file)
    if not p.is_file():
        print(f"ERROR: File not found: {p}", file=sys.stderr)
        return 2

    with p.open("rb") as fh:
        if b"\x00" in fh.read(4096):
            print(f"ERROR: Binary file skipped: {p}", file=sys.stderr)
            return 2

    lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    if args.line_range:
        try:
            s_str, e_str = args.line_range.split(":", 1)
            s, e = int(s_str), int(e_str)
            if s < 1 or e < s:
                raise ValueError
        except ValueError:
            print(f"ERROR: Invalid --range '{args.line_range}'. Expected START:END (e.g. 1:80).", file=sys.stderr)
            return 2
        s, e = max(1, s), min(len(lines), e)
        for i in range(s, e + 1):
            print(f"{i:5d} | {lines[i - 1]}")
        return 0

    min_body = max(2, args.min_body)
    if p.suffix.lower() == ".py":
        rendered = elide_python(lines, min_body)
    elif p.suffix.lower() in BRACED_EXTS:
        rendered = elide_braced(lines, min_body, ext=p.suffix.lower())
    else:
        rendered = [f"{i + 1:5d} | {ln}" for i, ln in enumerate(lines)]

    truncated = False
    if len(rendered) > args.max_lines:
        rendered = rendered[: args.max_lines]
        truncated = True
    body = "\n".join(rendered)
    if len(body.encode("utf-8")) > args.max_bytes:
        body = body.encode("utf-8")[: args.max_bytes].decode("utf-8", errors="ignore")
        truncated = True

    print(f"=== FILEMAP: {p.name} ({len(lines)} lines) ===")
    print(body)
    if truncated:
        print(f"... [TRUNCATED: use --range START:END to inspect specific lines of {p.name}] ...")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
