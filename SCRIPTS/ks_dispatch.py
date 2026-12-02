#!/usr/bin/env python3
"""Resolve, measure tokens, or bundle exact files dispatched by any /ks-* slash command for any AI harness."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import MANIFESTS_DIR, ROOT, estimate_tokens, parse_frontmatter, walk_repo  # noqa: E402


def load_commands_manifest() -> dict:
    p = MANIFESTS_DIR / "commands.json"
    if p.is_file():
        return json.loads(p.read_text(encoding="utf-8"))
    cmds: dict[str, dict] = {}
    for md in sorted((ROOT / "COMMANDS").glob("ks-*.md")):
        fm = parse_frontmatter(md.read_text(encoding="utf-8"))
        cid = str(fm.get("id") or md.stem)
        cmds[cid] = {
            "id": cid,
            "command": str(fm.get("command") or f"/{cid}"),
            "description": str(fm.get("description") or ""),
            "args": str(fm.get("args") or ""),
            "command_file": md.relative_to(ROOT).as_posix(),
            "core": list(fm.get("core") or []),
            "skills": list(fm.get("skills") or []),
            "packs": list(fm.get("packs") or []),
            "agent": str(fm.get("ks_agent") or fm.get("agent") or ""),
            "agents": list(fm.get("agents") or []),
            "subagents": list(fm.get("subagents") or []),
            "rules": list(fm.get("rules") or []),
            "manifests": list(fm.get("manifests") or []),
            "scripts": list(fm.get("scripts") or []),
            "auto_detect_stack": str(fm.get("auto_detect_stack") or "").lower() == "true",
            "stack_inject": list(fm.get("stack_inject") or ["rules"]),
        }
    return {"schema_version": "1.1.0", "stack": "Kawsar-Stack", "commands": cmds}


def detect_stack_files(repo_dir: Path) -> tuple[list[str], dict[str, list[str]]]:
    smap_p = MANIFESTS_DIR / "stack-mappings.json"
    reg_p = MANIFESTS_DIR / "registry.json"
    if not smap_p.is_file() or not reg_p.is_file() or not repo_dir.is_dir():
        return [], {"rules": [], "packs": [], "agents": []}
    smap = json.loads(smap_p.read_text(encoding="utf-8"))
    reg = json.loads(reg_p.read_text(encoding="utf-8"))
    path_by_id = {e["id"]: e["path"] for e in reg.get("entries", [])}

    marker_files: set[str] = set()
    exts: set[str] = set()
    for p in walk_repo(repo_dir):
        rel = p.relative_to(repo_dir)
        if len(rel.parts) <= 2:
            marker_files.add(p.name)
        if p.suffix:
            exts.add(p.suffix.lower())

    matched: list[str] = []
    extra: dict[str, list[str]] = {"rules": [], "packs": [], "agents": []}
    for sname, cfg in smap.get("stacks", {}).items():
        if any(f in marker_files for f in cfg.get("files", [])) or any(e in exts for e in cfg.get("extensions", [])):
            matched.append(sname)
            for k in ("rules", "packs", "agents"):
                for ref in cfg.get(k, []):
                    rp = path_by_id.get(ref)
                    if rp and rp not in extra[k]:
                        extra[k].append(rp)
    return matched, extra


def resolve_path(rel: str, mode: str) -> str:
    if mode == "abs" or (mode == "auto" and Path.cwd().resolve() != ROOT):
        return (ROOT / rel).as_posix()
    return rel


def merge_unique(base: list[str], add: list[str]) -> list[str]:
    out = list(base)
    for item in add:
        if item and item not in out:
            out.append(item)
    return out


def compute_bundle_list(entry: dict, extra: dict[str, list[str]], no_core: bool, include_subagents: bool) -> dict[str, list[str]]:
    inject = set(entry.get("stack_inject") or ["rules"])
    core_files = [] if no_core else list(entry.get("core") or [])
    cmd_files = [entry["command_file"]]
    skill_files = list(entry.get("skills") or [])
    pack_files = merge_unique(list(entry.get("packs") or []), extra["packs"] if "packs" in inject else [])
    rule_files = merge_unique(list(entry.get("rules") or []), extra["rules"] if "rules" in inject else [])

    primary_agent = [entry["agent"]] if entry.get("agent") else []
    subagents = list(entry.get("subagents") or [])
    # Any extra agents from frontmatter `agents` not equal to primary agent are subagent dispatch targets
    for a in entry.get("agents") or []:
        if a not in primary_agent and a not in subagents:
            subagents.append(a)
    if "agents" in inject:
        subagents = merge_unique(subagents, extra["agents"])

    inline_agents = merge_unique(primary_agent, subagents if include_subagents else [])
    return {
        "core": core_files,
        "command": cmd_files,
        "skills": skill_files,
        "packs": pack_files,
        "agents": inline_agents,
        "subagents": [] if include_subagents else subagents,
        "rules": rule_files,
        "manifests": list(entry.get("manifests") or []),
        "scripts": list(entry.get("scripts") or []),
    }


def measure_tokens(file_groups: dict[str, list[str]]) -> tuple[int, dict[str, int]]:
    per_file: dict[str, int] = {}
    total = 0
    for cat in ("core", "command", "skills", "packs", "agents", "rules"):
        for rel in file_groups.get(cat, []):
            fp = ROOT / rel
            if fp.is_file():
                tok = estimate_tokens(fp.read_text(encoding="utf-8", errors="replace"))
                per_file[rel] = tok
                total += tok
    return total, per_file


def main() -> int:
    ap = argparse.ArgumentParser(description="Inspect, measure tokens, or bundle files sent by a /ks-* slash command.")
    ap.add_argument("command", nargs="?", help="Command name (e.g. ks-review or /ks-review)")
    ap.add_argument("--list", action="store_true", help="List all available /ks-* commands with token estimates")
    ap.add_argument("--repo", help="Optional target repository directory for auto-detected stack files")
    ap.add_argument("--bundle", action="store_true", help="Print a ready-to-inject markdown prompt bundle for any harness")
    ap.add_argument("--no-core", action="store_true", help="Omit CORE/ files (when already injected in system prompt)")
    ap.add_argument("--include-subagents", action="store_true", help="Inline subagent prompts (for single-agent harnesses)")
    ap.add_argument("--tokens", action="store_true", help="Print exact per-file and total token estimate")
    ap.add_argument("--json", action="store_true", help="Print structured JSON")
    ap.add_argument("--abs", dest="path_mode", action="store_const", const="abs", default="auto")
    ap.add_argument("--rel", dest="path_mode", action="store_const", const="rel")
    args = ap.parse_args()

    manifest = load_commands_manifest()
    cmds: dict[str, dict] = manifest.get("commands", {})

    if args.list or not args.command:
        if args.json:
            print(json.dumps(manifest, indent=2))
            return 0
        print(f"Kawsar-Stack Slash Commands ({len(cmds)}):")
        for cid in sorted(cmds.keys()):
            c = cmds[cid]
            groups = compute_bundle_list(c, {"rules": [], "packs": [], "agents": []}, args.no_core, args.include_subagents)
            tok_total, per_file = measure_tokens(groups)
            print(f"  {c['command']:16} ~{tok_total:5d} tok ({len(per_file):2d} files) | {c['description']}")
        return 0

    key = args.command.lstrip("/").strip()
    if key not in cmds:
        print(f"ERROR: Unknown command '{args.command}'. Available: {', '.join(sorted(cmds.keys()))}", file=sys.stderr)
        return 2

    entry = dict(cmds[key])
    detected_stacks: list[str] = []
    extra = {"rules": [], "packs": [], "agents": []}
    if args.repo and entry.get("auto_detect_stack"):
        detected_stacks, extra = detect_stack_files(Path(args.repo).resolve())

    groups = compute_bundle_list(entry, extra, args.no_core, args.include_subagents)
    tok_total, per_file = measure_tokens(groups)

    resolved = {
        "id": entry["id"],
        "command": entry["command"],
        "description": entry["description"],
        "args": entry["args"],
        "stack_root": ROOT.as_posix(),
        "detected_stacks": detected_stacks,
        "inline_files_count": len(per_file),
        "tokens_est": tok_total,
        "tokens_by_file": per_file,
        "files": {cat: [resolve_path(x, args.path_mode) for x in lst] for cat, lst in groups.items()},
    }

    if args.json:
        print(json.dumps(resolved, indent=2))
        return 0

    if args.tokens:
        print(f"Command: {entry['command']} | Inline files: {len(per_file)} | Total est: ~{tok_total} tokens")
        for rel, tok in per_file.items():
            print(f"  {tok:5d} tok  {rel}")
        if groups["subagents"]:
            print(f"  (subagent dispatch pointers, not inlined: {', '.join(groups['subagents'])})")
        if groups["scripts"]:
            print(f"  (scripts, executed via ks-run, not inlined: {', '.join(groups['scripts'])})")
        return 0

    if args.bundle:
        print(f"# Kawsar-Stack Command Bundle: {entry['command']}")
        print(f"> KAWSAR_STACK_DIR={ROOT.as_posix()}")
        if detected_stacks:
            print(f"> Auto-detected stacks: {', '.join(detected_stacks)}")
        print()
        for cat in ("core", "command", "skills", "packs", "agents", "rules"):
            for rel in groups[cat]:
                fp = ROOT / rel
                if fp.is_file():
                    print(f"---\n<!-- FILE: {rel} -->\n")
                    print(fp.read_text(encoding="utf-8").rstrip())
                    print()
        if groups["subagents"]:
            print("---\n## Fresh-Context Subagent Prompts (Pass to Subagents Only)")
            for sa in groups["subagents"]:
                print(f"- Subagent: `{(ROOT / sa).as_posix()}`")
        if groups["scripts"]:
            print("\n---\n## Runnable Scripts (Invoke via `ks-run`)")
            for s in groups["scripts"]:
                print(f"- Script: `{(ROOT / s).as_posix()}`")
        print(f"\n<!-- BUNDLE_TOKENS_EST: {tok_total} | FILES: {len(per_file)} -->")
        return 0

    print(f"Command: {entry['command']} {entry['args']}")
    print(f"Purpose: {entry['description']}")
    print(f"Context load: {len(per_file)} inline markdown files (~{tok_total} tokens) + {len(groups['scripts'])} script(s)")
    if detected_stacks:
        print(f"Detected stacks: {', '.join(detected_stacks)}")
    for section, paths in resolved["files"].items():
        if paths:
            print(f"\n[{section.upper()}]")
            for p in paths:
                print(f"  - {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
