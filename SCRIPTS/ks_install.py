#!/usr/bin/env python3
"""Universal harness-agnostic installer and prompt exporter for Kawsar-Stack."""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import ROOT, run_git  # noqa: E402


def link_or_copy(src: Path, dst: Path, copy_mode: bool, stamp_root: bool = False) -> str:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.is_symlink() or dst.is_file():
        dst.unlink()
    elif dst.is_dir():
        shutil.rmtree(dst)
    if not copy_mode and not stamp_root:
        try:
            dst.symlink_to(src.resolve(), target_is_directory=src.is_dir())
            return "symlink"
        except OSError:
            pass
    if src.is_dir():
        shutil.copytree(src, dst)
    elif stamp_root and src.suffix == ".md":
        text = src.read_text(encoding="utf-8")
        text = text.replace("${KAWSAR_STACK_DIR:-.}", ROOT.as_posix()).replace("${KAWSAR_STACK_DIR}", ROOT.as_posix())
        dst.write_text(text, encoding="utf-8")
    else:
        shutil.copy2(src, dst)
    return "copy"


def resolve_git_hooks_dir(repo: Path) -> Path | None:
    rc, out, _ = run_git(["rev-parse", "--git-path", "hooks"], repo)
    if rc == 0 and out.strip():
        hp = Path(out.strip())
        return hp if hp.is_absolute() else (repo / hp).resolve()
    fallback = repo / ".git" / "hooks"
    return fallback if fallback.is_dir() else None


def main() -> int:
    ap = argparse.ArgumentParser(description="Install Kawsar-Stack assets into any AI harness directory.")
    ap.add_argument("--commands-dir", help="Target directory for /ks-* slash command .md files")
    ap.add_argument("--skills-dir", help="Target directory for Kawsar-Stack skill folders (ks-*)")
    ap.add_argument("--include-packs", action="store_true", help="With --skills-dir, also install all 14 PACKS/")
    ap.add_argument("--agents-dir", help="Target directory for Kawsar-Stack agent .md files")
    ap.add_argument("--rules-dir", help="Target directory for Kawsar-Stack core + rule .md files")
    ap.add_argument("--hook-repo", help="Install portable pre-commit hook into <repo>'s git hooks directory")
    ap.add_argument("--copy", action="store_true", help="Copy files instead of symlinking (stamps absolute stack path)")
    ap.add_argument("--print-system-prompt", action="store_true", help="Print ready-to-paste system prompt with absolute KAWSAR_STACK_DIR")
    args = ap.parse_args()

    did_work = False

    if args.print_system_prompt:
        sys_md = (ROOT / "CORE" / "KS-SYSTEM.md").read_text(encoding="utf-8")
        modes_md = (ROOT / "CORE" / "KS-MODES.md").read_text(encoding="utf-8")
        common_md = (ROOT / "RULES" / "common.md").read_text(encoding="utf-8")
        print(f"<!-- KAWSAR_STACK_DIR={ROOT.as_posix()} -->\n")
        for chunk in (sys_md, modes_md, common_md):
            print(chunk.replace("${KAWSAR_STACK_DIR:-.}", ROOT.as_posix()).rstrip())
            print("\n---\n")
        return 0

    if args.commands_dir:
        out = Path(args.commands_dir).expanduser().resolve()
        count = 0
        for p in sorted((ROOT / "COMMANDS").glob("ks-*.md")):
            link_or_copy(p, out / p.name, args.copy, stamp_root=args.copy)
            count += 1
        print(f"Installed {count} /ks-* commands -> {out}")
        did_work = True

    if args.skills_dir:
        out = Path(args.skills_dir).expanduser().resolve()
        count = 0
        for d in sorted((ROOT / "SKILLS").glob("ks-*")):
            if d.is_dir():
                link_or_copy(d, out / d.name, args.copy)
                count += 1
        if args.include_packs:
            for d in sorted((ROOT / "PACKS").iterdir()):
                if d.is_dir() and (d / "SKILL.md").is_file():
                    link_or_copy(d, out / f"ks-pack-{d.name}", args.copy)
                    count += 1
        print(f"Installed {count} skill folders -> {out}")
        did_work = True

    if args.agents_dir:
        out = Path(args.agents_dir).expanduser().resolve()
        count = 0
        for p in sorted((ROOT / "AGENTS").rglob("*.md")):
            link_or_copy(p, out / p.name, args.copy)
            count += 1
        print(f"Installed {count} agents -> {out}")
        did_work = True

    if args.rules_dir:
        out = Path(args.rules_dir).expanduser().resolve()
        count = 0
        for core_src, dst_name in (
            (ROOT / "CORE" / "KS-SYSTEM.md", "ks-system.md"),
            (ROOT / "CORE" / "KS-MODES.md", "ks-modes.md"),
        ):
            link_or_copy(core_src, out / dst_name, args.copy, stamp_root=args.copy)
            count += 1
        for p in sorted((ROOT / "RULES").glob("*.md")):
            if p.name != "README.md":
                link_or_copy(p, out / f"ks-{p.name}", args.copy, stamp_root=args.copy)
                count += 1
        print(f"Installed {count} core + language rules -> {out}")
        did_work = True

    if args.hook_repo:
        repo = Path(args.hook_repo).expanduser().resolve()
        git_hooks = resolve_git_hooks_dir(repo)
        if git_hooks is None:
            print(f"ERROR: Not a git repository (no hooks dir): {repo}", file=sys.stderr)
            return 2
        git_hooks.mkdir(parents=True, exist_ok=True)
        dst = git_hooks / "pre-commit"
        link_or_copy(ROOT / "HOOKS" / "pre-commit", dst, args.copy)
        if os.name != "nt" and dst.is_file() and not dst.is_symlink():
            try:
                dst.chmod(0o755)
            except OSError:
                pass
        print(f"Installed pre-commit hook -> {dst}")
        did_work = True

    if not did_work:
        ap.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
