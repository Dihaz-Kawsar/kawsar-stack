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


def is_shell_shebang(path: Path) -> bool:
    try:
        first = path.read_text(encoding="utf-8", errors="replace").splitlines()[:1]
        return bool(first and first[0].startswith("#!") and ("bash" in first[0] or "/sh" in first[0] or " sh" in first[0]))
    except OSError:
        return False


def usable_bash() -> str | None:
    bash = shutil.which("bash")
    if not bash:
        return None
    if os.name == "nt" and "system32" in bash.lower():
        return None
    return bash


def check_file(path: Path, changed_lines: set[int] | None) -> list[str]:
    issues: list[str] = []
    ext = path.suffix.lower()

    try:
        raw_head = path.open("rb").read(4096)
        if b"\x00" in raw_head:
            return issues
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return [f"{path.name}: unreadable ({exc})"]

    for idx, line in enumerate(text.splitlines(), 1):
        if CONFLICT_RE.match(line) and (changed_lines is None or idx in changed_lines):
            issues.append(f"{path.name}:{idx}: unresolved merge conflict marker")

    if ext == ".py":
        try:
            compile(text, str(path), "exec")
        except SyntaxError as exc:
            issues.append(f"{path.name}:{exc.lineno or 1}: SyntaxError: {exc.msg}")
        linter = shutil.which("ruff") or shutil.which("flake8")
        if linter:
            stem = Path(linter).stem.lower()
            cmd = [linter, "check", "--output-format=concise", str(path)] if stem == "ruff" else [linter, str(path)]
            try:
                lp = subprocess.run(
                    cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30
                )
                matched_any = False
                for out_line in (lp.stdout + "\n" + lp.stderr).splitlines():
                    m = re.match(r"^.+?:(\d+):\d+:\s*(.+)$", out_line)
                    if m:
                        matched_any = True
                        ln = int(m.group(1))
                        if changed_lines is None or ln in changed_lines:
                            issues.append(f"{path.name}:{ln}: {m.group(2)}")
                if lp.returncode != 0 and not matched_any:
                    err_msg = (lp.stderr or lp.stdout).strip().splitlines()[:1]
                    issues.append(f"{path.name}: {stem} failed (rc={lp.returncode}): {err_msg[0] if err_msg else 'unknown error'}")
            except subprocess.TimeoutExpired:
                issues.append(f"{path.name}: linter timed out")

    elif ext == ".json":
        try:
            json.loads(text)
        except json.JSONDecodeError as exc:
            issues.append(f"{path.name}:{exc.lineno}: JSONDecodeError: {exc.msg}")

    elif ext == ".toml" and tomllib is not None:
        try:
            tomllib.loads(text)
        except Exception as exc:
            issues.append(f"{path.name}: TOML error: {exc}")

    elif ext in {".yml", ".yaml"}:
        for idx, line in enumerate(text.splitlines(), 1):
            if "\t" in line and (changed_lines is None or idx in changed_lines):
                issues.append(f"{path.name}:{idx}: tab character in YAML indentation")

    elif ext in {".js", ".mjs", ".cjs"} and shutil.which("node"):
        p = subprocess.run(
            ["node", "--check", str(path)], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20
        )
        if p.returncode != 0:
            issues.append((p.stderr or p.stdout).strip() or f"node --check failed on {path.name}")

    elif ext == ".sh" or (ext == "" and is_shell_shebang(path)):
        sh_bin = usable_bash() or shutil.which("sh")
        if sh_bin:
            p = subprocess.run(
                [sh_bin, "-n", str(path)], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=15
            )
            if p.returncode != 0:
                issues.append((p.stderr or p.stdout).strip() or f"{Path(sh_bin).name} -n failed on {path.name}")

    elif ext == ".go" and shutil.which("gofmt"):
        p = subprocess.run(
            ["gofmt", "-e", str(path)], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20
        )
        if p.returncode != 0:
            issues.append((p.stderr or p.stdout).strip() or f"gofmt syntax error in {path.name}")

    return issues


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
