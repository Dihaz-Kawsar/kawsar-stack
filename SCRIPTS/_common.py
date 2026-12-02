#!/usr/bin/env python3
"""Shared stdlib helpers for Kawsar-Stack scripts (DRY core)."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Iterator

ROOT = Path(__file__).resolve().parent.parent
MANIFESTS_DIR = ROOT / "MANIFESTS"
IGNORE_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "dist",
    "build",
    "target",
    "__pycache__",
    ".next",
    ".nuxt",
    ".svelte-kit",
    ".turbo",
    ".cache",
    ".tox",
    "coverage",
    "vendor",
    ".gradle",
    "Pods",
    "out",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".terraform",
    ".idea",
    ".vscode",
}


def ensure_scripts_path() -> None:
    """Guard against PYTHONSAFEPATH=1 / python3 -I stripping script directory from sys.path."""
    scripts_dir = str(Path(__file__).resolve().parent)
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)


def estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def _split_inline_list(inner: str) -> list[str]:
    """Linear-time quote-aware CSV splitter for YAML inline lists (immune to ReDoS & apostrophes)."""
    items: list[str] = []
    buf: list[str] = []
    quote: str | None = None
    i, n = 0, len(inner)
    while i < n:
        ch = inner[i]
        if quote is not None:
            if ch == "\\" and quote == '"' and i + 1 < n:
                buf.append(inner[i + 1])
                i += 2
                continue
            if ch == quote:
                quote = None
                i += 1
                continue
            buf.append(ch)
            i += 1
            continue
        if ch in ('"', "'") and not "".join(buf).strip():
            quote = ch
            i += 1
            continue
        if ch == ",":
            tok = "".join(buf).strip()
            if tok:
                items.append(tok)
            buf = []
            i += 1
            continue
        buf.append(ch)
        i += 1
    tok = "".join(buf).strip()
    if tok:
        items.append(tok)
    return items


def _strip_yaml_scalar(val: str) -> str:
    s = val.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in ('"', "'"):
        return s[1:-1]
    return s


def parse_frontmatter(text: str) -> dict[str, object]:
    norm = text.lstrip("\ufeff").replace("\r\n", "\n")
    if not norm.startswith("---\n"):
        return {}
    m_end = re.search(r"\n---(?:\n|$)", norm[4:])
    if not m_end:
        return {}
    block = norm[4 : 4 + m_end.start()]
    data: dict[str, object] = {}
    current_list_key: str | None = None
    for raw in block.splitlines():
        line = raw.rstrip()
        if not line or line.lstrip().startswith("#"):
            continue
        list_m = re.match(r"^\s*-\s+(.*)$", line)
        if list_m and current_list_key:
            data.setdefault(current_list_key, []).append(_strip_yaml_scalar(list_m.group(1)))  # type: ignore[union-attr]
            continue
        kv = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not kv:
            continue
        key, val = kv.group(1), kv.group(2).strip()
        if val == "":
            current_list_key = key
            data[key] = []
        elif val.startswith("[") and val.endswith("]"):
            current_list_key = None
            inner = val[1:-1].strip()
            data[key] = _split_inline_list(inner) if inner else []
        else:
            current_list_key = None
            data[key] = _strip_yaml_scalar(val)
    return data


def managed_md_files(root: Path = ROOT) -> list[tuple[str, Path]]:
    out: list[tuple[str, Path]] = []
    for p in sorted((root / "CORE").glob("*.md")):
        out.append(("core", p))
    for p in sorted((root / "SKILLS").glob("*/SKILL.md")):
        out.append(("skill", p))
    for p in sorted((root / "PACKS").glob("*/SKILL.md")):
        out.append(("pack", p))
    for p in sorted((root / "AGENTS").rglob("*.md")):
        out.append(("agent", p))
    for p in sorted((root / "COMMANDS").glob("*.md")):
        out.append(("command", p))
    for p in sorted((root / "RULES").glob("*.md")):
        if p.name != "README.md":
            out.append(("rule", p))
    return out


def walk_repo(root: Path, max_files: int = 25000, max_depth: int | None = None) -> Iterator[Path]:
    seen = 0
    root_resolved = root.resolve()
    for dirpath, dirnames, filenames in os.walk(root_resolved, onerror=lambda _e: None):
        base = Path(dirpath)
        rel_parts = base.relative_to(root_resolved).parts
        if max_depth is not None and len(rel_parts) >= max_depth:
            dirnames[:] = []
        else:
            dirnames[:] = sorted(d for d in dirnames if d not in IGNORE_DIRS)
        for fn in sorted(filenames):
            yield base / fn
            seen += 1
            if seen >= max_files:
                return


def run_git(args: list[str], cwd: Path, timeout: int = 15) -> tuple[int, str, str]:
    git_args = ["git", "-c", "core.quotepath=false", "-c", "diff.noprefix=false"]
    if args and args[0] == "diff":
        git_args.extend(["diff", "--no-ext-diff", *args[1:]])
    else:
        git_args.extend(args)
    try:
        proc = subprocess.run(
            git_args,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        return proc.returncode, proc.stdout, proc.stderr
    except FileNotFoundError:
        return 127, "", "git executable not found"
    except subprocess.TimeoutExpired:
        return 124, "", "git command timed out"


def git_toplevel_checked(cwd: Path) -> tuple[Path | None, str]:
    """Return (toplevel, error). error is '' for clean git repo or true non-git dir; non-empty on git failure."""
    rc, out, err = run_git(["rev-parse", "--show-toplevel"], cwd)
    if rc == 0 and out.strip():
        return Path(out.strip()).resolve(), ""
    err_l = (err or "").lower()
    if rc == 127 or "not a git repository" in err_l:
        return None, ""
    return None, (err.strip() or f"git rev-parse failed (rc={rc})")


def git_toplevel(cwd: Path) -> Path | None:
    top, _ = git_toplevel_checked(cwd)
    return top


def safe_relpath(path: Path, base: Path) -> str:
    try:
        return path.resolve().relative_to(base.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def unquote_git_path(raw: str) -> str:
    """Decode git C-quoted paths (e.g. paths containing spaces, quotes, or octal escapes)."""
    s = raw.strip()
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        inner = s[1:-1]
        out = bytearray()
        i, n = 0, len(inner)
        esc_map = {
            "n": 10,
            "r": 13,
            "t": 9,
            "b": 8,
            "f": 12,
            "a": 7,
            "v": 11,
            "\\": 92,
            '"': 34,
        }
        while i < n:
            if inner[i] == "\\" and i + 1 < n:
                nxt = inner[i + 1]
                if nxt in esc_map:
                    out.append(esc_map[nxt])
                    i += 2
                    continue
                if i + 3 < n and all(c in "01234567" for c in inner[i + 1 : i + 4]):
                    out.append(int(inner[i + 1 : i + 4], 8))
                    i += 4
                    continue
            out.extend(inner[i].encode("utf-8"))
            i += 1
        return out.decode("utf-8", errors="replace")
    return s


def parse_unified_diff_hunks(diff_text: str, toplevel: Path) -> dict[Path, dict[str, object]]:
    """Parse unified diff returning added lines, removed lines, and valid citation anchor lines per path."""
    hunks: dict[Path, dict[str, object]] = {}
    current: Path | None = None
    new_ln = 0
    old_ln = 0
    for line in diff_text.splitlines():
        if line.startswith("+++ "):
            target = line[4:]
            if target == "/dev/null":
                current = None
                continue
            target = unquote_git_path(target)
            if target.startswith("b/"):
                target = target[2:]
            current = (toplevel / target).resolve()
            hunks.setdefault(current, {"added": [], "removed": [], "anchor_lines": set()})
        elif line.startswith("@@ ") and current is not None:
            m = re.search(r"-(\d+)(?:,(\d+))?\s+\+(\d+)(?:,(\d+))?", line)
            if m:
                old_start = int(m.group(1))
                new_start = int(m.group(3))
                new_count = int(m.group(4)) if m.group(4) is not None else 1
                old_ln = old_start
                new_ln = new_start if new_count > 0 else -1
                if new_count == 0:
                    # Deletion-only hunk: anchor at adjacent line so audit citations remain verifiable
                    hunks[current]["anchor_lines"].add(max(1, new_start))  # type: ignore[union-attr]
        elif current is not None:
            if line.startswith("+") and not line.startswith("+++"):
                if new_ln > 0:
                    hunks[current]["added"].append((new_ln, line[1:]))  # type: ignore[union-attr]
                    hunks[current]["anchor_lines"].add(new_ln)  # type: ignore[union-attr]
                    new_ln += 1
            elif line.startswith("-") and not line.startswith("---"):
                hunks[current]["removed"].append((max(1, old_ln), line[1:]))  # type: ignore[union-attr]
                old_ln += 1
            elif line.startswith(" "):
                if new_ln > 0:
                    new_ln += 1
                old_ln += 1
    return hunks


def parse_unified_diff_added(diff_text: str, toplevel: Path) -> dict[Path, list[tuple[int, str]]]:
    """Return {resolved_file_path: [(line_no, line_text), ...]} for added lines only."""
    parsed = parse_unified_diff_hunks(diff_text, toplevel)
    return {p: list(data["added"]) for p, data in parsed.items()}  # type: ignore[arg-type]
