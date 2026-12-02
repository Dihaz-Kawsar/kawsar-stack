#!/usr/bin/env python3
"""Deterministic structural validator for compressed markdown docs (zero-dep stdlib)."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import estimate_tokens  # noqa: E402

SECRET_FILE_RE = re.compile(
    r"(^|/)(\.env(\..+)?|credentials(\.[^/]+)?|.*secret.*|.*\.(?:pem|key|p12|pfx)|id_(?:rsa|ed25519).*)$",
    re.I,
)
SECRET_VALUE_RE = re.compile(
    r"(AKIA[0-9A-Z]{16}|sk-(?:proj-|ant-)?(?=[A-Za-z0-9_-]*[0-9])[A-Za-z0-9_-]{20,}|"
    r"github_pat_[A-Za-z0-9_]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|"
    r"xox[baprs]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{35}|"
    r"(?:sk|rk)_live_[A-Za-z0-9]{16,}|-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----)"
)
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*$")
FENCE_RE = re.compile(r"^(\s*)(`{3,}|~{3,})(.*)$")
INLINE_CODE_RE = re.compile(r"`([^`\n]+)`")
URL_RE = re.compile(r"https?://[^\s<>)\"'\]]+")
PATH_RE = re.compile(r"(?<![A-Za-z0-9_:/.-])(?:[A-Za-z0-9_.-]+/)+[A-Za-z0-9_.-]+")
NUMBER_RE = re.compile(r"(?<![A-Za-z0-9_])\$?\d+(?:[.,]\d+)*(?:%|px|ms|s|kb|mb|gb|tok)?(?![A-Za-z0-9_])", re.I)


def is_secret_path(path: Path) -> bool:
    return bool(SECRET_FILE_RE.search(path.as_posix()))


def _extract_structure(text: str) -> dict[str, object]:
    norm = text.lstrip("\ufeff").replace("\r\n", "\n")
    frontmatter = ""
    body = norm
    if norm.startswith("---\n"):
        m_end = re.search(r"\n---(?:\n|$)", norm[4:])
        if m_end:
            frontmatter = norm[: 4 + m_end.end()].rstrip("\n")
            body = norm[4 + m_end.end() :]

    lines = body.splitlines()
    headings: list[str] = []
    fenced_blocks: list[str] = []
    indented_blocks: list[str] = []
    prose_lines: list[str] = []

    in_fence = False
    fence_char = ""
    fence_len = 0
    fence_buf: list[str] = []
    indent_buf: list[str] = []

    def flush_indent() -> None:
        if indent_buf:
            indented_blocks.append("\n".join(indent_buf))
            indent_buf.clear()

    prev_blank = True
    for line in lines:
        if in_fence:
            fence_buf.append(line)
            m_close = FENCE_RE.match(line)
            if m_close and m_close.group(2)[0] == fence_char and len(m_close.group(2)) >= fence_len and not m_close.group(3).strip():
                fenced_blocks.append("\n".join(fence_buf))
                fence_buf = []
                in_fence = False
            continue

        m_open = FENCE_RE.match(line)
        if m_open:
            flush_indent()
            in_fence = True
            fence_char = m_open.group(2)[0]
            fence_len = len(m_open.group(2))
            fence_buf = [line]
            prev_blank = False
            continue

        if (prev_blank or indent_buf) and (line.startswith("    ") or line.startswith("\t")) and not re.match(r"^\s*[-*+\d]+[.)]?\s+", line):
            indent_buf.append(line)
            prev_blank = False
            continue

        flush_indent()
        hm = HEADING_RE.match(line)
        if hm:
            headings.append(f"{hm.group(1)} {hm.group(2).strip()}")
        else:
            prose_lines.append(line)
        prev_blank = not line.strip()

    if in_fence and fence_buf:
        fenced_blocks.append("\n".join(fence_buf))
    flush_indent()

    prose = "\n".join(prose_lines)
    inline_codes = Counter(INLINE_CODE_RE.findall(prose))
    prose_no_inline = INLINE_CODE_RE.sub(" ", prose)
    urls = Counter(URL_RE.findall(prose_no_inline))
    prose_no_urls = URL_RE.sub(" ", prose_no_inline)
    paths = Counter(PATH_RE.findall(prose_no_urls))
    numbers = Counter(NUMBER_RE.findall(prose_no_urls))

    return {
        "frontmatter": frontmatter,
        "headings": headings,
        "fenced_blocks": fenced_blocks,
        "indented_blocks": indented_blocks,
        "inline_codes": inline_codes,
        "urls": urls,
        "paths": paths,
        "numbers": numbers,
        "tokens_est": estimate_tokens(norm),
    }


def _counter_diff(label: str, before: Counter[str], after: Counter[str]) -> list[str]:
    errs: list[str] = []
    missing = before - after
    added = after - before
    if missing:
        sample = ", ".join(f"{k!r} (x{v})" for k, v in list(missing.items())[:5])
        errs.append(f"Dropped {label}: {sample}")
    if added:
        sample = ", ".join(f"{k!r} (x{v})" for k, v in list(added.items())[:5])
        errs.append(f"Altered/invented {label}: {sample}")
    return errs


def verify_compression(
    original_path: Path,
    compressed_path: Path,
    allow_equal: bool = False,
) -> dict[str, object]:
    errors: list[str] = []
    for label, p in (("original", original_path), ("compressed", compressed_path)):
        if is_secret_path(p):
            errors.append(f"Refused secret-like {label} filename: {p.name}")
        if not p.is_file():
            errors.append(f"File not found ({label}): {p}")
    if errors:
        return {"status": "FAIL", "errors": errors, "before_tokens": 0, "after_tokens": 0, "saved_pct": 0.0}

    orig_text = original_path.read_text(encoding="utf-8", errors="replace")
    comp_text = compressed_path.read_text(encoding="utf-8", errors="replace")

    if SECRET_VALUE_RE.search(orig_text) or SECRET_VALUE_RE.search(comp_text):
        errors.append("Refused file containing secret/API key pattern")
        return {"status": "FAIL", "errors": errors, "before_tokens": 0, "after_tokens": 0, "saved_pct": 0.0}

    before = _extract_structure(orig_text)
    after = _extract_structure(comp_text)

    if before["frontmatter"] != after["frontmatter"]:
        errors.append("YAML frontmatter changed (must be preserved byte-exact)")
    if before["headings"] != after["headings"]:
        errors.append(f"Heading structure drifted (before={len(before['headings'])}, after={len(after['headings'])})")  # type: ignore[arg-type]
    if before["fenced_blocks"] != after["fenced_blocks"]:
        errors.append(
            f"Fenced code blocks changed (before={len(before['fenced_blocks'])}, after={len(after['fenced_blocks'])})"  # type: ignore[arg-type]
        )
    if before["indented_blocks"] != after["indented_blocks"]:
        errors.append("Indented code blocks changed (must be preserved byte-exact)")

    errors.extend(_counter_diff("inline code spans", before["inline_codes"], after["inline_codes"]))  # type: ignore[arg-type]
    errors.extend(_counter_diff("URLs", before["urls"], after["urls"]))  # type: ignore[arg-type]
    errors.extend(_counter_diff("file paths", before["paths"], after["paths"]))  # type: ignore[arg-type]
    errors.extend(_counter_diff("numeric values", before["numbers"], after["numbers"]))  # type: ignore[arg-type]

    b_tok = int(before["tokens_est"])  # type: ignore[arg-type]
    a_tok = int(after["tokens_est"])  # type: ignore[arg-type]
    saved_pct = round(((b_tok - a_tok) / max(1, b_tok)) * 100.0, 1)

    if not allow_equal and a_tok >= b_tok:
        errors.append(f"Compression did not reduce tokens (before={b_tok}, after={a_tok}; delta={saved_pct:+.1f}%)")

    return {
        "status": "PASS" if not errors else "FAIL",
        "original": str(original_path),
        "compressed": str(compressed_path),
        "before_tokens": b_tok,
        "after_tokens": a_tok,
        "saved_pct": saved_pct,
        "errors": errors,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify structural integrity and token savings of a compressed markdown file.")
    ap.add_argument("original", help="Path to original markdown file")
    ap.add_argument("compressed", help="Path to compressed markdown file")
    ap.add_argument("--allow-equal", action="store_true", help="Allow zero token delta (structural check only)")
    ap.add_argument("--json", action="store_true", help="Output structured JSON")
    args = ap.parse_args()

    res = verify_compression(Path(args.original).resolve(), Path(args.compressed).resolve(), allow_equal=args.allow_equal)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(
            f"=== Kawsar-Stack Doc Compress Check: {res['status']} ===\n"
            f"Tokens: {res['before_tokens']} -> {res['after_tokens']} ({res['saved_pct']:+.1f}% saved)"
        )
        for err in res["errors"]:  # type: ignore[union-attr]
            print(f"  - ERROR: {err}", file=sys.stderr)
    return 0 if res["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
