#!/usr/bin/env python3
"""Deterministic lookup over Kawsar-Stack registry, triggers, and stack mappings."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import MANIFESTS_DIR, ROOT, walk_repo  # noqa: E402

REGISTRY_PATH = MANIFESTS_DIR / "registry.json"
TRIGGERS_PATH = MANIFESTS_DIR / "triggers.json"
STACK_MAP_PATH = MANIFESTS_DIR / "stack-mappings.json"

SPECIAL_REPLACEMENTS = [
    (r"(?<![a-z0-9])c\+\+(?![a-z0-9])", " cpp "),
    (r"(?<![a-z0-9])c#(?![a-z0-9])", " csharp "),
    (r"(?<![a-z0-9])f#(?![a-z0-9])", " fsharp "),
    (r"(?<![a-z0-9])\.net(?![a-z0-9])", " dotnet "),
    (r"(?<![a-z0-9])node\.js(?![a-z0-9])", " nodejs "),
    (r"(?<![a-z0-9])next\.js(?![a-z0-9])", " nextjs "),
]


def load_json(path: Path) -> dict:
    if not path.is_file():
        print(f"ERROR: Missing manifest: {path}. Run: python3 {ROOT / 'SCRIPTS' / 'build_registry.py'}", file=sys.stderr)
        raise SystemExit(2)
    return json.loads(path.read_text(encoding="utf-8"))


def normalize_text(text: str) -> str:
    s = text.lower()
    for pat, rep in SPECIAL_REPLACEMENTS:
        s = re.sub(pat, rep, s)
    return s


def tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", normalize_text(text)))


def boundary_match(phrase: str, haystack: str) -> bool:
    pat = r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])"
    return bool(re.search(pat, haystack))


def resolve_display_path(rel_path: str, mode: str) -> str:
    if mode == "abs" or (mode == "auto" and Path.cwd().resolve() != ROOT):
        return (ROOT / rel_path).as_posix()
    return rel_path


def _detect_stack_data(repo_dir: Path, path_mode: str) -> tuple[list[str], list[dict[str, object]]]:
    reg = load_json(REGISTRY_PATH)
    by_id = {e["id"]: e for e in reg.get("entries", [])}
    smap = load_json(STACK_MAP_PATH)

    marker_files: set[str] = set()
    exts: set[str] = set()
    # Cap walk depth to 3 for instant turn-1 stack detection
    for p in walk_repo(repo_dir, max_files=5000, max_depth=3):
        rel = p.relative_to(repo_dir)
        if len(rel.parts) <= 2:
            marker_files.add(p.name)
        if p.suffix:
            exts.add(p.suffix.lower())

    matched: list[str] = []
    rec_ids: list[str] = ["common"] if "common" in by_id else []
    for stack_name, cfg in smap.get("stacks", {}).items():
        files_hit = any(f in marker_files for f in cfg.get("files", []))
        ext_hit = any(ext in exts for ext in cfg.get("extensions", []))
        if files_hit or ext_hit:
            matched.append(stack_name)
            for key in ("rules", "packs", "agents"):
                for ref in cfg.get(key, []):
                    if ref not in rec_ids:
                        rec_ids.append(ref)

    resolved_items = []
    for ref in rec_ids:
        e = by_id.get(ref)
        if e:
            resolved_items.append({**e, "resolved_path": resolve_display_path(e["path"], path_mode)})
    return matched, resolved_items


def _query_results(query: str, top_k: int, path_mode: str) -> list[dict[str, object]]:
    reg = load_json(REGISTRY_PATH)
    triggers = load_json(TRIGGERS_PATH)
    by_id = {e["id"]: e for e in reg.get("entries", [])}
    q_norm = normalize_text(query)
    q_toks = tokenize(query)

    scores: dict[str, float] = {}
    for route in triggers.get("routes", []):
        kws = [normalize_text(k).strip() for k in route.get("keywords", [])]
        hits = 0.0
        for kw in kws:
            if boundary_match(kw, q_norm):
                hits += 4.0 if " " in kw else 3.0
            else:
                kw_toks = tokenize(kw)
                if kw_toks and kw_toks.issubset(q_toks):
                    hits += 2.5
                elif len(kw_toks) > 1 and (kw_toks & q_toks):
                    hits += 1.0 * (len(kw_toks & q_toks) / len(kw_toks))
        if hits > 0:
            for key in ("core", "skills", "commands", "agents", "packs", "rules", "scripts"):
                for ref in route.get(key, []):
                    scores[ref] = scores.get(ref, 0.0) + hits

    for e in reg.get("entries", []):
        id_tags = tokenize(f"{e['id']} {' '.join(e.get('tags', []))}")
        desc_toks = tokenize(f"{e['title']} {e['summary']}")
        overlap_strong = len(q_toks & id_tags)
        overlap_weak = len((q_toks & desc_toks) - id_tags)
        weight = 0.5 if e["kind"] == "script" and overlap_strong == 0 else 1.0
        score_add = (overlap_strong * 2.0 + overlap_weak * 0.6) * weight
        if score_add > 0:
            scores[e["id"]] = scores.get(e["id"], 0.0) + score_add

    ranked = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))[:top_k]
    results = []
    for item_id, score in ranked:
        e = by_id.get(item_id)
        if e:
            results.append({**e, "score": round(score, 2), "resolved_path": resolve_display_path(e["path"], path_mode)})
    return results


def cmd_list(kind: str | None, path_mode: str, as_json: bool) -> int:
    reg = load_json(REGISTRY_PATH)
    entries = [e for e in reg.get("entries", []) if not kind or e["kind"] == kind]
    if kind and not entries:
        valid = sorted({e["kind"] for e in reg.get("entries", [])})
        print(f"ERROR: Unknown kind '{kind}'. Valid: {', '.join(valid)}", file=sys.stderr)
        return 2
    if as_json:
        out = [{**e, "resolved_path": resolve_display_path(e["path"], path_mode)} for e in entries]
        print(json.dumps({"root": ROOT.as_posix(), "entries": out}, indent=2))
        return 0
    for e in entries:
        p = resolve_display_path(e["path"], path_mode)
        print(f"[{e['kind']:7}] {e['id']:28} {p}  ({e['tokens_est']} tok)")
    return 0


def cmd_detect_stack(repo_dir: Path, path_mode: str, as_json: bool) -> int:
    if not repo_dir.is_dir():
        print(f"ERROR: Not a directory: {repo_dir}", file=sys.stderr)
        return 2
    matched, resolved_items = _detect_stack_data(repo_dir, path_mode)
    if as_json:
        print(json.dumps({"root": ROOT.as_posix(), "repo": repo_dir.as_posix(), "stacks": matched, "recommended": resolved_items}, indent=2))
        return 0

    print(f"Detected stacks in {repo_dir}: {', '.join(matched) if matched else 'none'}")
    for e in resolved_items:
        print(f"  [{e['kind']:7}] {e['id']:28} -> {e['resolved_path']} ({e['tokens_est']} tok)")
    return 0


def cmd_query(query: str, top_k: int, path_mode: str, as_json: bool) -> int:
    results = _query_results(query, top_k, path_mode)
    if as_json:
        print(json.dumps({"root": ROOT.as_posix(), "query": query, "results": results}, indent=2))
        return 0

    if not results:
        print(f"No specific match. Start with {resolve_display_path('CORE/KS-SYSTEM.md', path_mode)} and {resolve_display_path('SKILLS/ks-router/SKILL.md', path_mode)}.")
        return 0

    print(f"Kawsar-Stack lookup for: {query!r}")
    for e in results:
        print(f"  [{e['kind']:7}] {e['id']:28} -> {e['resolved_path']}  ({e['tokens_est']} tok) | {e['summary']}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Search Kawsar-Stack skills, commands, agents, rules, packs, and scripts.")
    ap.add_argument("query", nargs="*", help="Task description or keywords")
    ap.add_argument("--top", type=int, default=8, help="Max results (default: 8)")
    ap.add_argument("--detect-stack", metavar="DIR", help="Detect tech stack for repository DIR")
    ap.add_argument("--list", nargs="?", const="ALL", metavar="KIND", help="List entries (optionally filtered by kind)")
    ap.add_argument("--json", action="store_true", help="Output structured JSON")
    ap.add_argument("--abs", dest="path_mode", action="store_const", const="abs", default="auto", help="Always output absolute paths")
    ap.add_argument("--rel", dest="path_mode", action="store_const", const="rel", help="Always output stack-relative paths")
    args = ap.parse_args()

    if args.list is not None:
        return cmd_list(None if args.list == "ALL" else args.list, args.path_mode, args.json)
    if args.detect_stack and args.query:
        repo_dir = Path(args.detect_stack).resolve()
        if not repo_dir.is_dir():
            print(f"ERROR: Not a directory: {repo_dir}", file=sys.stderr)
            return 2
        q_str = " ".join(args.query)
        if args.json:
            stacks, recommended = _detect_stack_data(repo_dir, args.path_mode)
            results = _query_results(q_str, args.top, args.path_mode)
            print(
                json.dumps(
                    {
                        "root": ROOT.as_posix(),
                        "repo": repo_dir.as_posix(),
                        "detected_stacks": stacks,
                        "stacks": stacks,
                        "recommended": recommended,
                        "query": q_str,
                        "results": results,
                    },
                    indent=2,
                )
            )
            return 0
        rc1 = cmd_detect_stack(repo_dir, args.path_mode, False)
        print()
        rc2 = cmd_query(q_str, args.top, args.path_mode, False)
        return rc1 or rc2
    if args.detect_stack:
        return cmd_detect_stack(Path(args.detect_stack).resolve(), args.path_mode, args.json)
    if args.query:
        return cmd_query(" ".join(args.query), args.top, args.path_mode, args.json)
    ap.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
