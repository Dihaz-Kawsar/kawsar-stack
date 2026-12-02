#!/usr/bin/env python3
"""Portable Stop / Pre-Completion hook verifying that dirty repos passed submit_gate.py."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "SCRIPTS"))
from _common import git_toplevel_checked, run_git  # noqa: E402
from submit_gate import compute_tree_fingerprint, verified_receipt_path  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description="Stop/pre-completion hook checking verified Kawsar-Stack gate receipt.")
    ap.add_argument("--repo", default=".", help="Target repository directory")
    args = ap.parse_args()

    repo = Path(args.repo).resolve()
    toplevel, git_err = git_toplevel_checked(repo)
    if git_err:
        print(f"KS-STOP-HOOK ERROR: git failed: {git_err}", file=sys.stderr)
        return 2
    if toplevel is None:
        return 0

    rc_st, status_out, err_st = run_git(["status", "--porcelain=v1", "-z", "-uall"], toplevel)
    if rc_st != 0:
        print(f"KS-STOP-HOOK ERROR: git status failed: {err_st.strip()}", file=sys.stderr)
        return 2
    if not status_out:
        return 0

    rc_ds, diff_staged, err_ds = run_git(["diff", "--cached", "--unified=0", "--no-color"], toplevel)
    if rc_ds != 0:
        print(f"KS-STOP-HOOK ERROR: git diff --cached failed: {err_ds.strip()}", file=sys.stderr)
        return 2
    rc_du, diff_unstaged, err_du = run_git(["diff", "--unified=0", "--no-color"], toplevel)
    if rc_du != 0:
        print(f"KS-STOP-HOOK ERROR: git diff failed: {err_du.strip()}", file=sys.stderr)
        return 2

    fp = compute_tree_fingerprint(toplevel, status_out, diff_staged, diff_unstaged)

    receipt_p = verified_receipt_path(toplevel)
    if receipt_p.is_file() and not receipt_p.is_symlink():
        try:
            data = json.loads(receipt_p.read_text(encoding="utf-8"))
            if isinstance(data, dict) and data.get("fingerprint") == fp:
                print(f"KS-STOP-HOOK OK: verified gate receipt matches {fp}.")
                return 0
        except Exception:
            pass

    print(
        f"KS-STOP-HOOK BLOCKED: Repository has unverified changes (fingerprint {fp}).\n"
        f"Run `ks-run gate --repo {toplevel} --double-confirm` "
        "(Pass 1 -> execute --check-cmd + 3-persona --audit - <<'EOF' -> Pass 2) before finishing.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
