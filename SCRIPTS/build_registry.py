#!/usr/bin/env python3
"""Generate MANIFESTS/registry.json, MANIFESTS/commands.json, and DOCS/INVENTORY.md from disk and validate cross-references."""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import IGNORE_DIRS, MANIFESTS_DIR, ROOT, estimate_tokens, managed_md_files, parse_frontmatter, walk_repo  # noqa: E402

FORBIDDEN_CMD_MANIFESTS = {
    "MANIFESTS/registry.json",
    "MANIFESTS/commands.json",
    "MANIFESTS/triggers.json",
    "MANIFESTS/stack-mappings.json",
}

EXTRA_FILE_DESCRIPTIONS: dict[str, tuple[str, str]] = {
    "AGENTS.md": ("Always-On", "Universal root entrypoint auto-discovered by coding harnesses that read AGENTS.md."),
    "README.md": ("Docs", "Project overview, quick install instructions, and directory summary."),
    "INSTALL.md": ("Docs", "Cross-platform installation, update, flags, environment setup, and custom harness guide."),
    "CONTRIBUTING.md": ("Docs", "Contribution ground rules and required pre-PR validation commands."),
    "CHANGELOG.md": ("Docs", "Release version history."),
    "LICENSE": ("Meta", "MIT License."),
    "package.json": ("Installer/CI", "npm package metadata, bin shims (kawsar-stack, ks-stack, ks-run), scripts, and tarball file list."),
    ".gitignore": ("Meta", "Git ignore patterns for bytecode, tarballs, and local session files."),
    "bin/kawsar-stack.mjs": ("Installer/CI", "Zero-dependency Windows/macOS/Linux CLI installer, 24-harness detector/picker, SymLink vs Copy modes, updater, and uninstaller."),
    "bin/ks-run.mjs": ("Runtime Wrapper", "Cross-platform zero-dep script runner: auto-resolves stack root, probes Python 3.9+ safely on Windows, sets UTF-8/PYTHONPATH, pure-Node fallback when Python is absent."),
    "HOOKS/pre-commit": ("Hooks", "Portable POSIX sh git pre-commit hook using ks-run or safe Python probing for staged hygiene and syntax checks."),
    "HOOKS/ks-stop-hook.py": ("Hooks", "Portable Stop/pre-completion hook checking that dirty repos have a verified submit_gate.py receipt matching the live tree fingerprint."),
    "HOOKS/README.md": ("Docs", "Instructions for installing and using Kawsar-Stack git and stop hooks."),
    "RULES/README.md": ("Docs", "Overview of always-on common rules vs on-demand language rules."),
    "DOCS/GUIDE.md": ("Docs", "User handbook explaining commands, workflows, verification gates, and troubleshooting."),
    "DOCS/ARCHITECTURE.md": ("Docs", "Design overview of loading lifecycle, verification tiers, and harness compatibility."),
    "DOCS/INVENTORY.md": ("Docs", "Auto-generated complete file-by-file inventory and exact per-command context token breakdown."),
    "SCRIPTS/_common.py": ("Runtime Scripts", "Shared stdlib helpers (frontmatter parser, BOM-safe, UTF-8 git runner, diff parser, safe paths, repo walker)."),
    "MANIFESTS/registry.json": ("Manifests", "Auto-generated machine index of all managed stack entries (queried by ks_lookup.py; never loaded raw into prompts)."),
    "MANIFESTS/commands.json": ("Manifests", "Auto-generated command dispatch map used by ks_dispatch.py and external harnesses."),
    "MANIFESTS/triggers.json": ("Manifests", "Keyword-to-asset routing rules consumed by ks_lookup.py."),
    "MANIFESTS/stack-mappings.json": ("Manifests", "File/extension markers mapping detected repo stacks to language rules, packs, and stack reviewers."),
    "MANIFESTS/tool-contract.json": ("Manifests", "Abstract agent capability and model-tier vocabulary validated by build_registry.py."),
    "MANIFESTS/profiles/lean.json": ("Manifests", "Minimal core-only file list profile."),
    "MANIFESTS/profiles/full.json": ("Manifests", "Full stack file list profile."),
    "MANIFESTS/schemas/profile.schema.json": ("Manifests", "JSON Schema describing profile manifest structure."),
    "MANIFESTS/schemas/registry.schema.json": ("Manifests", "JSON Schema describing registry.json structure."),
    ".github/workflows/ci.yml": ("Installer/CI", "GitHub Actions CI running syntax, manifest freshness, and stack validation on Ubuntu, macOS, and Windows."),
    ".github/PULL_REQUEST_TEMPLATE.md": ("Installer/CI", "Pull request checklist template."),
    ".github/ISSUE_TEMPLATE/bug_report.md": ("Installer/CI", "GitHub bug report issue template."),
    ".github/ISSUE_TEMPLATE/feature_request.md": ("Installer/CI", "GitHub feature request issue template."),
    "TESTS/test_stack_penalizer.py": ("Tests", "Hard-penalizer adversarial test suite verifying security, multi-language fake-test blocking, overwrite guard, UI audit, doc compression, and hooks."),
    "TESTS/test_cli_runner.mjs": ("Tests", "Cross-platform CLI test suite verifying symlinked ks-run, path traversal blocking, Node fallbacks, Antigravity de-cluttered install, and OpenCode rules wiring."),
}


def first_heading(text: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return ""


def derive_tags(kind: str, item_id: str, fm: dict[str, object], path: Path) -> list[str]:
    raw = fm.get("triggers") or fm.get("tags") or []
    tags = [raw] if isinstance(raw, str) else list(raw) if isinstance(raw, list) else []
    if not tags:
        tokens = [t for t in re.split(r"[^a-z0-9]+", item_id.lower()) if t and t not in {"ks", "pack", "rule"}]
        tags.extend(tokens)
        if kind == "command" and fm.get("command"):
            tags.append(str(fm["command"]).lstrip("/"))
        if kind == "agent" and fm.get("tier"):
            tags.append(str(fm["tier"]))
        if kind == "rule":
            tags.append(path.stem.lower())
    return sorted({str(t).strip().lower() for t in tags if str(t).strip()})


def entry_for_md(path: Path, kind: str) -> dict[str, object]:
    text = path.read_text(encoding="utf-8")
    fm = parse_frontmatter(text)
    rel = path.relative_to(ROOT).as_posix()
    default_id = path.parent.name if path.name == "SKILL.md" else path.stem
    item_id = str(fm.get("id") or default_id)
    title = str(fm.get("name") or fm.get("command") or first_heading(text) or item_id)
    desc = str(fm.get("description") or fm.get("role") or title)
    return {
        "id": item_id,
        "kind": kind,
        "path": rel,
        "title": title,
        "summary": desc,
        "lines": len(text.splitlines()),
        "tokens_est": estimate_tokens(text),
        "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest()[:16],
        "tags": derive_tags(kind, item_id, fm, path),
    }


def script_docstring(text: str) -> str:
    try:
        doc = ast.get_docstring(ast.parse(text)) or ""
        return doc.strip().splitlines()[0] if doc.strip() else ""
    except SyntaxError:
        return ""


def collect_entries() -> list[dict[str, object]]:
    entries: list[dict[str, object]] = []
    for kind, p in managed_md_files(ROOT):
        entries.append(entry_for_md(p, kind))
    for p in sorted((ROOT / "SCRIPTS").glob("*.py")):
        if p.name.startswith("_"):
            continue
        text = p.read_text(encoding="utf-8")
        doc = script_docstring(text)
        entries.append({
            "id": p.stem,
            "kind": "script",
            "path": p.relative_to(ROOT).as_posix(),
            "title": p.name,
            "summary": doc or p.name,
            "lines": len(text.splitlines()),
            "tokens_est": estimate_tokens(text),
            "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest()[:16],
            "tags": sorted({"script", p.stem.lower(), *p.stem.lower().split("_")}),
        })
    return entries


def build_commands_manifest() -> dict[str, object]:
    commands: dict[str, dict[str, object]] = {}
    for p in sorted((ROOT / "COMMANDS").glob("ks-*.md")):
        fm = parse_frontmatter(p.read_text(encoding="utf-8"))
        cid = str(fm.get("id") or p.stem)
        commands[cid] = {
            "id": cid,
            "command": str(fm.get("command") or f"/{cid}"),
            "description": str(fm.get("description") or ""),
            "args": str(fm.get("args") or ""),
            "command_file": p.relative_to(ROOT).as_posix(),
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
    return {
        "schema_version": "1.1.0",
        "stack": "Kawsar-Stack",
        "total": len(commands),
        "commands": commands,
    }


def validate_cross_refs(entries: list[dict[str, object]]) -> list[str]:
    errors: list[str] = []
    kind_by_id = {str(e["id"]): str(e["kind"]) for e in entries}

    key_to_kind = {
        "core": "core",
        "skills": "skill",
        "packs": "pack",
        "commands": "command",
        "agents": "agent",
        "rules": "rule",
        "scripts": "script",
    }

    tpath = MANIFESTS_DIR / "triggers.json"
    if tpath.is_file():
        try:
            tdata = json.loads(tpath.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"triggers.json invalid JSON: {exc}")
            tdata = {}
        for idx, route in enumerate(tdata.get("routes", [])):
            for key, expected_kind in key_to_kind.items():
                for ref in route.get(key, []):
                    actual = kind_by_id.get(ref)
                    if actual is None:
                        errors.append(f"triggers.json route[{idx}] unknown {key} id: {ref}")
                    elif actual != expected_kind:
                        errors.append(f"triggers.json route[{idx}] '{ref}' is kind '{actual}', expected '{expected_kind}'")

    spath = MANIFESTS_DIR / "stack-mappings.json"
    if spath.is_file():
        try:
            sdata = json.loads(spath.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"stack-mappings.json invalid JSON: {exc}")
            sdata = {}
        for sname, cfg in sdata.get("stacks", {}).items():
            for key, expected_kind in (("rules", "rule"), ("packs", "pack"), ("agents", "agent")):
                for ref in cfg.get(key, []):
                    actual = kind_by_id.get(ref)
                    if actual is None:
                        errors.append(f"stack-mappings.json ({sname}) unknown {key} id: {ref}")
                    elif actual != expected_kind:
                        errors.append(f"stack-mappings.json ({sname}) '{ref}' is kind '{actual}', expected '{expected_kind}'")

    for prof in sorted((MANIFESTS_DIR / "profiles").glob("*.json")):
        try:
            pdata = json.loads(prof.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{prof.relative_to(ROOT)} invalid JSON: {exc}")
            continue
        for rel in pdata.get("include", []):
            if not (ROOT / rel).is_file():
                errors.append(f"{prof.relative_to(ROOT)} missing include file: {rel}")

    valid_tiers: set[str] = set()
    valid_caps: set[str] = set()
    valid_contracts: set[str] = set()
    tc_path = MANIFESTS_DIR / "tool-contract.json"
    if tc_path.is_file():
        try:
            tc = json.loads(tc_path.read_text(encoding="utf-8"))
            valid_tiers = set(tc.get("tiers", {}).keys())
            valid_caps = set(tc.get("capabilities", {}).keys())
            valid_contracts = set(tc.get("output_contracts", {}).keys())
        except json.JSONDecodeError as exc:
            errors.append(f"tool-contract.json invalid JSON: {exc}")

    for kind, p in managed_md_files(ROOT):
        if kind not in {"command", "agent"}:
            continue
        fm = parse_frontmatter(p.read_text(encoding="utf-8"))
        rel = p.relative_to(ROOT).as_posix()
        for field in ("core", "skills", "packs", "agents", "subagents", "rules", "manifests", "scripts"):
            for ref in fm.get(field, []) or []:
                ref_str = str(ref)
                if kind == "command" and field == "manifests" and ref_str in FORBIDDEN_CMD_MANIFESTS:
                    errors.append(f"{rel}: forbidden large JSON manifest '{ref_str}' in command frontmatter (query via ks-run lookup instead)")
                    continue
                if not (ROOT / ref_str).is_file():
                    errors.append(f"{rel}: missing {field} reference '{ref_str}'")
        if kind == "command":
            aref = str(fm.get("ks_agent") or fm.get("agent") or "")
            if aref and not (ROOT / aref).is_file():
                errors.append(f"{rel}: missing ks_agent reference '{aref}'")
        if kind == "agent":
            tier = str(fm.get("tier") or "")
            if valid_tiers and tier not in valid_tiers:
                errors.append(f"{rel}: invalid tier '{tier}' (valid: {sorted(valid_tiers)})")
            for cap in fm.get("capabilities", []) or []:
                if valid_caps and str(cap) not in valid_caps:
                    errors.append(f"{rel}: invalid capability '{cap}' (valid: {sorted(valid_caps)})")
            oc = str(fm.get("output_contract") or "")
            if valid_contracts and oc not in valid_contracts:
                errors.append(f"{rel}: invalid output_contract '{oc}' (valid: {sorted(valid_contracts)})")

    return errors


def build_registry_obj(entries: list[dict[str, object]]) -> dict[str, object]:
    counts: dict[str, int] = {}
    for e in entries:
        k = str(e["kind"])
        counts[k] = counts.get(k, 0) + 1
    return {
        "schema_version": "1.1.0",
        "stack": "Kawsar-Stack",
        "counts": counts,
        "total": len(entries),
        "entries": entries,
    }


def _file_tokens(rel: str) -> int:
    fp = ROOT / rel
    if not fp.is_file():
        return 0
    return estimate_tokens(fp.read_text(encoding="utf-8", errors="replace"))


def build_inventory_md(entries: list[dict[str, object]], cmds_obj: dict[str, object], reg_text: str, cmds_text: str) -> str:
    by_path = {str(e["path"]): e for e in entries}
    cmds: dict[str, dict] = cmds_obj["commands"]  # type: ignore[assignment]
    generated_toks = {
        "MANIFESTS/registry.json": estimate_tokens(reg_text),
        "MANIFESTS/commands.json": estimate_tokens(cmds_text),
    }

    lines: list[str] = [
        "# Kawsar-Stack Complete File & Command Inventory",
        "",
        "> Auto-generated by `SCRIPTS/build_registry.py` (verified in CI). Do not hand-edit.",
        "",
        "## How Slash Commands Work Across Harnesses",
        "",
        "1. When installed via `kawsar-stack`, your harness receives the self-contained `COMMANDS/ks-*.md` prompt files, `SKILLS/ks-*` folders, `AGENTS/*.md`, and core `RULES/`.",
        "2. Editors that strip YAML frontmatter still run the full workflow because every `COMMANDS/ks-*.md` body contains its own executable steps, verification criteria, and `ks-run` calls.",
        "3. `ks-run <tool>` (installed alongside `kawsar-stack`) auto-resolves `~/.kawsar-stack` (no manual `KAWSAR_STACK_DIR` export needed), probes Python 3.9+ safely on Windows/macOS/Linux, and falls back to pure Node.js for `lookup`, `dispatch`, and basic `gate` when Python is absent.",
        "4. Large JSON indexes (`MANIFESTS/registry.json`, `triggers.json`, `commands.json`, `stack-mappings.json`) are queried by scripts and are NEVER inlined into LLM command prompts.",
        "",
        f"## Slash Commands Context Token Breakdown ({len(cmds)} Commands)",
        "",
        "Token estimates use `chars / 4` across all inlined markdown files (excluding scripts and fresh-context subagents, which are passed only when spawned).",
        "",
        "| Command | Command-Only | Standalone Bundle (with Core) | Bundle (`--no-core`) | Inline Files | Fresh Subagents | Scripts |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]

    for cid in sorted(cmds.keys()):
        c = cmds[cid]
        cmd_tok = _file_tokens(c["command_file"])
        primary_agent = [c["agent"]] if c.get("agent") else []
        subagents = list(c.get("subagents") or [])
        for a in c.get("agents") or []:
            if a not in primary_agent and a not in subagents:
                subagents.append(a)
        inline_no_core = [c["command_file"]] + list(c.get("skills") or []) + list(c.get("packs") or []) + primary_agent + list(c.get("rules") or [])
        inline_full = list(c.get("core") or []) + inline_no_core
        tok_full = sum(_file_tokens(x) for x in inline_full)
        tok_nocore = sum(_file_tokens(x) for x in inline_no_core)
        lines.append(
            f"| `{c['command']}` | ~{cmd_tok} | ~{tok_full} | ~{tok_nocore} | {len(inline_full)} | {len(subagents)} | {len(c.get('scripts') or [])} |"
        )

    lines.extend(["", "## Every File in Kawsar-Stack", ""])
    lines.append("| File | Category | ~Tokens | What It Does |")
    lines.append("|---|---|---:|---|")

    all_files = sorted(
        p.relative_to(ROOT).as_posix()
        for p in walk_repo(ROOT, max_files=10000)
        if p.is_file() and not any(part in IGNORE_DIRS for part in p.relative_to(ROOT).parts)
    )
    if "DOCS/INVENTORY.md" not in all_files:
        all_files.append("DOCS/INVENTORY.md")
        all_files.sort()

    for rel in all_files:
        if rel in by_path:
            e = by_path[rel]
            cat = str(e["kind"]).capitalize()
            tok = int(e["tokens_est"])
            desc = str(e["summary"]).replace("|", "/")
        elif rel in EXTRA_FILE_DESCRIPTIONS:
            cat, desc = EXTRA_FILE_DESCRIPTIONS[rel]
            tok = generated_toks[rel] if rel in generated_toks else (_file_tokens(rel) if rel != "DOCS/INVENTORY.md" else 0)
        else:
            cat = "Other"
            tok = _file_tokens(rel)
            desc = "Repository asset."
        tok_col = "auto" if rel == "DOCS/INVENTORY.md" else f"~{tok}"
        lines.append(f"| `{rel}` | {cat} | {tok_col} | {desc} |")

    lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Build or check MANIFESTS/registry.json, MANIFESTS/commands.json, and DOCS/INVENTORY.md.")
    ap.add_argument("--check", action="store_true", help="Verify generated files are up to date without writing")
    args = ap.parse_args()

    entries = collect_entries()
    ids = [str(e["id"]) for e in entries]
    if len(ids) != len(set(ids)):
        dups = sorted({x for x in ids if ids.count(x) > 1})
        print(f"ERROR: Duplicate IDs found: {dups}", file=sys.stderr)
        return 1

    ref_errors = validate_cross_refs(entries)
    if ref_errors:
        for err in ref_errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    registry = build_registry_obj(entries)
    reg_text = json.dumps(registry, indent=2) + "\n"
    cmds_obj = build_commands_manifest()
    cmds_text = json.dumps(cmds_obj, indent=2) + "\n"
    inv_text = build_inventory_md(entries, cmds_obj, reg_text, cmds_text)

    reg_out = MANIFESTS_DIR / "registry.json"
    cmds_out = MANIFESTS_DIR / "commands.json"
    inv_out = ROOT / "DOCS" / "INVENTORY.md"

    if args.check:
        if not reg_out.is_file() or reg_out.read_text(encoding="utf-8") != reg_text:
            print("ERROR: MANIFESTS/registry.json is stale. Run: python3 -B SCRIPTS/build_registry.py", file=sys.stderr)
            return 1
        if not cmds_out.is_file() or cmds_out.read_text(encoding="utf-8") != cmds_text:
            print("ERROR: MANIFESTS/commands.json is stale. Run: python3 -B SCRIPTS/build_registry.py", file=sys.stderr)
            return 1
        if not inv_out.is_file() or inv_out.read_text(encoding="utf-8") != inv_text:
            print("ERROR: DOCS/INVENTORY.md is stale. Run: python3 -B SCRIPTS/build_registry.py", file=sys.stderr)
            return 1
        print(
            f"OK: MANIFESTS/registry.json ({len(entries)} entries), MANIFESTS/commands.json ({cmds_obj['total']} commands), and DOCS/INVENTORY.md are fresh."
        )
        return 0

    MANIFESTS_DIR.mkdir(parents=True, exist_ok=True)
    inv_out.parent.mkdir(parents=True, exist_ok=True)
    reg_out.write_text(reg_text, encoding="utf-8")
    cmds_out.write_text(cmds_text, encoding="utf-8")
    inv_out.write_text(inv_text, encoding="utf-8")
    print(
        f"Built MANIFESTS/registry.json ({len(entries)} entries: {registry['counts']}), "
        f"MANIFESTS/commands.json ({cmds_obj['total']} commands), and DOCS/INVENTORY.md"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
