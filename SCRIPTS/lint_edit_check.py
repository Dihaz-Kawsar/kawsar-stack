#!/usr/bin/env python3
"""Diff-filtered syntax, conflict-marker, and lint checker (zero __pycache__ pollution; cross-OS)."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import git_toplevel_checked, parse_unified_diff_added, run_git  # noqa: E402

try:
    import tomllib  # Python 3.11+
except ImportError:  # pragma: no cover
    tomllib = None  # type: ignore[assignment]

CONFLICT_RE = re.compile(r"^(<<<<<<<\s|=======\s*$|>>>>>>>\s)")


def collect_git_targets(repo: Path, staged_only: bool) -> tuple[dict[Path, set[int] | None], str]:
    toplevel, git_err = git_toplevel_checked(repo)
    if git_err:
        return {}, git_err
    if toplevel is None:
        return {}, ""
    targets: dict[Path, set[int] | None] = {}

    rc_s, diff_staged, err_s = run_git(["diff", "--cached", "--unified=0", "--no-color"], toplevel)
    if rc_s != 0:
        return {}, err_s.strip() or f"git diff --cached failed (rc={rc_s})"
    for p, added in parse_unified_diff_added(diff_staged, toplevel).items():
        if p.is_file() and added:
            targets.setdefault(p, set()).update(ln for ln, _ in added)  # type: ignore[union-attr]

    if not staged_only:
        rc_u, diff_unstaged, err_u = run_git(["diff", "--unified=0", "--no-color"], toplevel)
        if rc_u != 0:
            return {}, err_u.strip() or f"git diff failed (rc={rc_u})"
        for p, added in parse_unified_diff_added(diff_unstaged, toplevel).items():
            if p.is_file() and added:
                if targets.get(p) is None and p in targets:
                    continue
                targets.setdefault(p, set()).update(ln for ln, _ in added)  # type: ignore[union-attr]

        rc_o, untracked, err_o = run_git(["ls-files", "--others", "--exclude-standard"], toplevel)
        if rc_o != 0:
            return {}, err_o.strip() or f"git ls-files failed (rc={rc_o})"
        for rel in untracked.splitlines():
            p = (toplevel / rel.strip()).resolve()
            if p.is_file():
                targets[p] = None  # full-file check for brand-new files

    return targets, ""


def detect_shell_kind(text: str, ext: str) -> str | None:
    first = text.splitlines()[:1]
    if first and first[0].startswith("#!"):
        shebang = first[0].lower()
        if "bash" in shebang:
            return "bash"
        if "/sh" in shebang or " sh" in shebang or shebang.endswith("sh"):
            return "sh"
    if ext == ".bash":
        return "bash"
    if ext == ".sh":
        return "sh"
    return None


def usable_shell(kind: str) -> str | None:
    order = ["bash", "sh"] if kind == "bash" else ["sh", "bash"]
    for name in order:
        cand = shutil.which(name)
        if not cand:
            continue
        if os.name == "nt" and "system32" in cand.lower():
            continue
        return cand
    return None


def _run_linter(cmd: list[str], label: str, timeout: int = 20) -> tuple[int, str, str]:
    try:
        p = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return 124, "", f"{label} timed out after {timeout}s"
    except OSError as exc:
        return 127, "", f"{label} failed to launch: {exc}"


def check_text(
    display_name: str,
    text: str,
    ext: str,
    changed_lines: set[int] | None,
    disk_path: Path | None = None,
) -> list[str]:
    """Lint/syntax-check text content (supports both disk files and staged git blobs)."""
    issues: list[str] = []

    for idx, line in enumerate(text.splitlines(), 1):
        if CONFLICT_RE.match(line) and (changed_lines is None or idx in changed_lines):
            issues.append(f"{display_name}:{idx}: unresolved merge conflict marker")

    tmp_path: Path | None = None

    def ensure_path() -> Path:
        nonlocal tmp_path
        if disk_path is not None:
            return disk_path
        if tmp_path is None:
            fd, raw = tempfile.mkstemp(suffix=ext or ".txt", prefix="ks_lint_")
            os.close(fd)
            tmp_path = Path(raw)
            tmp_path.write_text(text, encoding="utf-8")
        return tmp_path

    try:
        if ext == ".py":
            try:
                compile(text, display_name, "exec")
            except SyntaxError as exc:
                issues.append(f"{display_name}:{exc.lineno or 1}: SyntaxError: {exc.msg}")
            linter = shutil.which("ruff") or shutil.which("flake8")
            if linter:
                stem = Path(linter).stem.lower()
                target = ensure_path()
                cmd = [linter, "check", "--output-format=concise", str(target)] if stem == "ruff" else [linter, str(target)]
                rc, out, err = _run_linter(cmd, stem, timeout=30)
                if rc == 124:
                    issues.append(f"{display_name}: {err}")
                else:
                    matched_any = False
                    for out_line in (out + "\n" + err).splitlines():
                        m = re.match(r"^.+?:(\d+):\d+:\s*(.+)$", out_line)
                        if m:
                            matched_any = True
                            ln = int(m.group(1))
                            if changed_lines is None or ln in changed_lines:
                                issues.append(f"{display_name}:{ln}: {m.group(2)}")
                    if rc != 0 and not matched_any:
                        err_msg = (err or out).strip().splitlines()[:1]
                        issues.append(f"{display_name}: {stem} failed (rc={rc}): {err_msg[0] if err_msg else 'unknown error'}")

        elif ext == ".json":
            try:
                json.loads(text)
            except json.JSONDecodeError as exc:
                issues.append(f"{display_name}:{exc.lineno}: JSONDecodeError: {exc.msg}")

        elif ext == ".toml" and tomllib is not None:
            try:
                tomllib.loads(text)
            except Exception as exc:
                issues.append(f"{display_name}: TOML error: {exc}")

        elif ext in {".yml", ".yaml"}:
            for idx, line in enumerate(text.splitlines(), 1):
                if "\t" in line and (changed_lines is None or idx in changed_lines):
                    issues.append(f"{display_name}:{idx}: tab character in YAML indentation")

        elif ext in {".js", ".mjs", ".cjs"} and shutil.which("node"):
            rc, out, err = _run_linter(["node", "--check", str(ensure_path())], "node --check", timeout=20)
            if rc != 0:
                issues.append((err or out).strip() or f"node --check failed on {display_name}")

        elif ext in {".sh", ".bash"} or (ext == "" and detect_shell_kind(text, ext) is not None):
            sh_kind = detect_shell_kind(text, ext) or "sh"
            sh_bin = usable_shell(sh_kind)
            if sh_bin:
                rc, out, err = _run_linter([sh_bin, "-n", str(ensure_path())], f"{Path(sh_bin).name} -n", timeout=15)
                if rc != 0:
                    issues.append((err or out).strip() or f"{Path(sh_bin).name} -n failed on {display_name}")

        elif ext == ".go" and shutil.which("gofmt"):
            rc, out, err = _run_linter(["gofmt", "-e", str(ensure_path())], "gofmt", timeout=20)
            if rc != 0:
                issues.append((err or out).strip() or f"gofmt syntax error in {display_name}")
    finally:
        if tmp_path is not None:
            tmp_path.unlink(missing_ok=True)

    return issues


def check_file(path: Path, changed_lines: set[int] | None) -> list[str]:
    ext = path.suffix.lower()
    try:
        with path.open("rb") as fh:
            if b"\x00" in fh.read(4096):
                return []
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return [f"{path.name}: unreadable ({exc})"]
    return check_text(path.name, text, ext, changed_lines, disk_path=path)


def main() -> int:
    ap = argparse.ArgumentParser(description="Check syntax, conflict markers, and lint on files or git-modified lines.")
    ap.add_argument("files", nargs="*", help="Files to check")
    ap.add_argument("--git-diff", action="store_true", help="Auto-detect modified/staged/untracked files from git")
    ap.add_argument("--staged", action="store_true", help="With --git-diff, check staged changes only")
    ap.add_argument("--repo", default=".", help="Repository root for --git-diff")
    args = ap.parse_args()

    targets: dict[Path, set[int] | None] = {}
    if args.git_diff:
        repo = Path(args.repo).resolve()
        git_targets, git_err = collect_git_targets(repo, args.staged)
        if git_err:
            print(f"ERROR: git failed in {repo}: {git_err}", file=sys.stderr)
            return 2
        if not git_targets and not args.files:
            top, _ = git_toplevel_checked(repo)
            if top is None:
                print(f"VERIFICATION_TIER: DEGRADED(no_git) - {repo} is not a git repo; pass explicit file paths to lint_edit_check.py.")
                return 0
        targets.update(git_targets)

    for f in args.files:
        p = Path(f).resolve()
        if not p.is_file():
            print(f"ERROR: File not found: {f}", file=sys.stderr)
            return 2
        targets[p] = None

    if not targets:
        print("No files to check.")
        return 0

    all_issues: list[str] = []
    for p, lines in sorted(targets.items()):
        all_issues.extend(check_file(p, lines))

    if all_issues:
        print(f"LINT/SYNTAX ISSUES ({len(all_issues)}):", file=sys.stderr)
        for iss in all_issues:
            print(f"  - {iss}", file=sys.stderr)
        return 1

    print(f"OK: {len(targets)} file(s) passed syntax/lint checks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
