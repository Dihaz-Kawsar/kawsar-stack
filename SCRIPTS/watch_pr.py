#!/usr/bin/env python3
"""Bounded GitHub PR/CI/review poller (handles CheckRun + StatusContext + isDraft + BLOCKED/UNSTABLE + null reviewDecision)."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time

FIELDS = "number,state,isDraft,mergeStateStatus,reviewDecision,statusCheckRollup,comments,reviews"
FAIL_CONCLUSIONS = {"FAILURE", "ERROR", "TIMED_OUT", "CANCELLED", "ACTION_REQUIRED", "STARTUP_FAILURE"}


def fetch_pr(pr: str) -> tuple[dict | None, str]:
    try:
        proc = subprocess.run(
            ["gh", "pr", "view", pr, "--json", FIELDS],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
    except FileNotFoundError:
        return None, "gh CLI not found in PATH"
    except subprocess.TimeoutExpired:
        return None, "gh pr view timed out"
    if proc.returncode != 0:
        return None, (proc.stderr or proc.stdout).strip() or f"gh exited {proc.returncode}"
    try:
        return json.loads(proc.stdout), ""
    except json.JSONDecodeError as exc:
        return None, f"invalid JSON from gh: {exc}"


def classify_checks(rollup: list[dict]) -> tuple[list[str], list[str]]:
    failed: list[str] = []
    pending: list[str] = []
    for item in rollup or []:
        if "context" in item and "state" in item:  # Legacy StatusContext
            name = str(item.get("context") or "status")
            st = str(item.get("state") or "").upper()
            if st in {"FAILURE", "ERROR"}:
                failed.append(name)
            elif st in {"PENDING", "EXPECTED", ""}:
                pending.append(name)
        else:  # CheckRun
            name = str(item.get("name") or "check")
            status = str(item.get("status") or "").upper()
            conclusion = str(item.get("conclusion") or "").upper()
            if conclusion in FAIL_CONCLUSIONS:
                failed.append(name)
            elif status != "COMPLETED":
                pending.append(name)
    return failed, pending


def evaluate_poll(
    data: dict,
    until: str,
    seen_comments: int | None,
    seen_reviews: int | None,
) -> tuple[int | None, str, int, int]:
    """Pure state evaluation for testability. Returns (exit_code_or_None, message, new_comments, new_reviews)."""
    state = str(data.get("state") or "")
    comments = data.get("comments") or []
    reviews = data.get("reviews") or []
    c_len, r_len = len(comments), len(reviews)

    if state == "MERGED":
        return 0, "stop: merged", c_len, r_len
    if state == "CLOSED":
        return 1, "stop: closed", c_len, r_len

    if seen_comments is not None and c_len > seen_comments and until == "any":
        return 1, f"stop: {c_len - seen_comments} new comment(s)", c_len, r_len
    if seen_reviews is not None and r_len > seen_reviews and until == "any":
        return 1, f"stop: {r_len - seen_reviews} new review(s)", c_len, r_len

    rollup = data.get("statusCheckRollup") or []
    failed, pending = classify_checks(rollup)
    if failed:
        return 1, f"stop: failed checks ({', '.join(failed[:5])})", c_len, r_len

    merge_state = str(data.get("mergeStateStatus") or "").upper()
    if merge_state in {"DIRTY", "BEHIND"}:
        return 1, f"stop: mergeStateStatus={merge_state}", c_len, r_len

    review_dec = str(data.get("reviewDecision") or "").upper()
    if review_dec == "CHANGES_REQUESTED":
        return 1, "stop: changes requested", c_len, r_len

    is_draft = bool(data.get("isDraft"))

    # Empty statusCheckRollup is not treated as ready/green unless PR explicitly has checks or clean merge state
    checks_green = bool(rollup) and not pending
    if checks_green:
        if until == "green":
            return 0, "stop: checks green", c_len, r_len
        if until in {"ready", "any"}:
            if not is_draft and merge_state not in {"BLOCKED", "UNSTABLE", "DRAFT"} and review_dec in {"APPROVED", ""}:
                return 0, "stop: ready", c_len, r_len

    return None, "", c_len, r_len


def main() -> int:
    ap = argparse.ArgumentParser(description="Watch a GitHub PR until checks pass, ready, or action needed.")
    ap.add_argument("pr", help="PR number or URL")
    ap.add_argument("--interval", type=int, default=30, help="Poll interval seconds (min 5, default 30)")
    ap.add_argument("--max-minutes", type=int, default=60, help="Max watch duration in minutes (min 1, default 60)")
    ap.add_argument("--until", choices=["green", "ready", "any"], default="ready")
    args = ap.parse_args()

    if not shutil.which("gh"):
        print("stop: gh CLI not installed in PATH", file=sys.stderr, flush=True)
        return 2

    interval = max(5, args.interval)
    deadline = time.monotonic() + max(1, args.max_minutes) * 60
    consecutive_errors = 0
    seen_comments: int | None = None
    seen_reviews: int | None = None

    while True:
        data, err = fetch_pr(args.pr)
        if data is None:
            consecutive_errors += 1
            print(f"warn: {err} ({consecutive_errors}/5)", file=sys.stderr, flush=True)
            if consecutive_errors >= 5:
                print("stop: 5 consecutive gh errors", flush=True)
                return 1
        else:
            consecutive_errors = 0
            rc, msg, new_c, new_r = evaluate_poll(data, args.until, seen_comments, seen_reviews)
            if seen_comments is not None and new_c > seen_comments and rc is None:
                print(f"event: {new_c - seen_comments} new comment(s)", flush=True)
            if seen_reviews is not None and new_r > seen_reviews and rc is None:
                print(f"event: {new_r - seen_reviews} new review(s)", flush=True)
            seen_comments, seen_reviews = new_c, new_r
            if rc is not None:
                print(msg, flush=True)
                return rc

        remaining = deadline - time.monotonic()
        if remaining <= 0:
            print("stop: timeout", flush=True)
            return 1
        time.sleep(min(interval, remaining))


if __name__ == "__main__":
    raise SystemExit(main())
