#!/usr/bin/env python3
"""Validate Kawsar-Stack: zero upstream traces, strict frontmatter, valid JSON, CLI verb drift, valid paths & syntax."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import IGNORE_DIRS, MANIFESTS_DIR, ROOT, managed_md_files, parse_frontmatter, walk_repo  # noqa: E402

FORBIDDEN_PATTERNS: list[tuple[str, str]] = [
    (r"\bpstack\b", "upstream brand reference"),
    (r"\bpoteto\b", "upstream brand reference"),
    (r"\beverything-claude-code\b", "upstream brand reference"),
    (r"\bdeepseek-stack\b", "upstream brand reference"),
    (r"\bds-stack\b", "upstream brand reference"),
    (r"\bhyperframes?\b", "upstream brand reference"),
    (r"\bheygen\b", "upstream SaaS reference"),
    (r"\btermius-kira\b|\bterminus-kira\b|\bkiraclaw\b", "upstream harness reference"),
    (r"\bswe-agent\b|\bsweagent\b", "upstream harness reference"),
    (r"\bcaveman\b|\bultracave\b|\bmegacave\b|\bcavecrew\b|\bcavemem\b|\bcave_snake_code\b", "upstream brand reference"),
    (r"\bhomunculus\b|\bnanoclaw\b|\bdmux\b|\bcursor-team-kit\b", "upstream tool lock-in"),
    (r"\.claude/|\.cursor/|\.windsurf/|\.codex/|\.clinerules|\.aider|CLAUDE\.md|CURSOR\.md|GEMINI\.md|WINDSURF\.md|copilot-instructions\.md", "harness-specific path lock-in"),
    (r"\bTodoWrite\b|\bAskUserQuestion\b|\bMultiEdit\b|\bNotebookEdit\b|\bExitPlanMode\b|\bEnterPlanMode\b|\bWebFetch\b|\bPreToolUse\b|\bPostToolUse\b", "harness-specific tool/hook lock-in"),
    (r"claude-opus-5-5|claude-fable|gemini-4-neon|gpt-6-astra", "fictional model slug"),
    (r"npx\s+ecc-agentshield|ccg-workflow|codeagent-wrapper", "missing external CLI lock-in"),
    (r"\becc:", "upstream namespace prefix"),
]

LOCAL_REF_RE = re.compile(
    r"(?<![A-Za-z0-9_/:])(?:CORE|SKILLS|PACKS|AGENTS|COMMANDS|RULES|MANIFESTS|SCRIPTS|HOOKS|DOCS)/"
    r"(?:pre-commit|[A-Za-z0-9_./-]+\.(?:md|py|json|sh|ts|yaml|yml|toml))"
)
KS_RUN_VERB_RE = re.compile(r"(?:`|^\s*(?:\$\s*)?)ks-run\s+([a-z][a-z0-9_-]*)\b", re.M)

REQUIRED_FM_BY_KIND: dict[str, tuple[str, ...]] = {
    "core": ("id", "name", "kind", "description"),
    "skill": ("id", "name", "tier", "description", "triggers"),
    "pack": ("id", "name", "tier", "description", "triggers"),
    "agent": ("id", "role", "access", "tier", "capabilities", "skills", "output_contract"),
    "command": ("id", "name", "command", "description", "args", "core", "skills", "ks_agent", "rules", "scripts"),
    "rule": ("id", "name", "kind", "description"),
}


def load_ks_run_aliases() -> set[str]:
    runner = ROOT / "bin" / "ks-run.mjs"
    if not runner.is_file():
        return set()
    src = runner.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"export\s+const\s+TOOL_ALIASES\s*=\s*\{([\s\S]*?)\};", src)
    if not m:
        return set()
    return {a or b for a, b in re.findall(r"""(?:"([a-z0-9_-]+)"|([a-z0-9_-]+))\s*:""", m.group(1))}


def main() -> int:
    errors: list[str] = []
    valid_cli_verbs = load_ks_run_aliases()

    # 1. Scan all text files (respecting IGNORE_DIRS) for forbidden patterns, broken local refs, and CLI verb drift
    for p in walk_repo(ROOT, max_files=10000):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        if any(part in IGNORE_DIRS for part in p.relative_to(ROOT).parts):
            continue
        if p.suffix not in {".md", ".py", ".mjs", ".json", ".txt", ".sh", ""}:
            continue
        text = p.read_text(encoding="utf-8", errors="replace")

        if rel != "SCRIPTS/validate_stack.py" and not rel.startswith("TESTS/"):
            for pat, reason in FORBIDDEN_PATTERNS:
                if rel == "bin/kawsar-stack.mjs" and reason == "harness-specific path lock-in":
                    continue
                if re.search(pat, text, re.I):
                    errors.append(f"{rel}: forbidden pattern ({reason}) matched /{pat}/")

        if not rel.startswith("TESTS/"):
            for ref in LOCAL_REF_RE.findall(text):
                if "*" in ref or "<" in ref or ">" in ref:
                    continue
                if not (ROOT / ref).exists():
                    errors.append(f"{rel}: broken local reference '{ref}'")

        if p.suffix == ".md" and valid_cli_verbs and rel != "CHANGELOG.md":
            for verb in KS_RUN_VERB_RE.findall(text):
                if verb not in valid_cli_verbs:
                    errors.append(f"{rel}: unknown ks-run verb '{verb}' (not in bin/ks-run.mjs TOOL_ALIASES)")

    # 2. Strict frontmatter & unique ID check on all managed markdown files
    seen_ids: dict[str, str] = {}
    for kind, p in managed_md_files(ROOT):
        rel = p.relative_to(ROOT).as_posix()
        fm = parse_frontmatter(p.read_text(encoding="utf-8"))
        if not fm:
            errors.append(f"{rel}: missing valid YAML frontmatter")
            continue
        for req in REQUIRED_FM_BY_KIND[kind]:
            if not fm.get(req):
                errors.append(f"{rel}: frontmatter missing required field '{req}'")
        if kind == "command" and "agent" in fm:
            errors.append(f"{rel}: use 'ks_agent:' instead of reserved harness key 'agent:' (collides with OpenCode)")
        item_id = str(fm.get("id") or "")
        if item_id:
            if item_id in seen_ids:
                errors.append(f"{rel}: duplicate id '{item_id}' (already in {seen_ids[item_id]})")
            seen_ids[item_id] = rel

    # 3. Validate ALL JSON files in MANIFESTS/
    for jp in sorted(MANIFESTS_DIR.rglob("*.json")):
        try:
            json.loads(jp.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{jp.relative_to(ROOT).as_posix()}: invalid JSON: {exc}")

    # 4. Registry, commands.json, and DOCS/INVENTORY.md freshness + cross-ref validation
    br = subprocess.run(
        [sys.executable, "-B", str(ROOT / "SCRIPTS" / "build_registry.py"), "--check"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if br.returncode != 0:
        msg = (br.stderr or br.stdout).strip()
        errors.append(f"build_registry --check failed: {msg}")

    # 5. Syntax check all SCRIPTS/*.py, HOOKS/*.py, TESTS/*.py, HOOKS/pre-commit, bin/*.mjs, TESTS/*.mjs
    py_files = (
        list((ROOT / "SCRIPTS").glob("*.py"))
        + list((ROOT / "HOOKS").glob("*.py"))
        + (list((ROOT / "TESTS").glob("*.py")) if (ROOT / "TESTS").is_dir() else [])
    )
    for sp in sorted(py_files):
        try:
            compile(sp.read_text(encoding="utf-8"), str(sp), "exec")
        except SyntaxError as exc:
            errors.append(f"{sp.relative_to(ROOT).as_posix()}: Python SyntaxError: {exc}")

    hook = ROOT / "HOOKS" / "pre-commit"
    sh_bin = shutil.which("sh")
    if hook.is_file() and sh_bin and not (os.name == "nt" and "system32" in sh_bin.lower()):
        hp = subprocess.run(
            [sh_bin, "-n", str(hook)], capture_output=True, text=True, encoding="utf-8", errors="replace"
        )
        if hp.returncode != 0:
            errors.append(f"HOOKS/pre-commit: sh syntax error: {hp.stderr.strip()}")

    if shutil.which("node"):
        mjs_files = list((ROOT / "bin").glob("*.mjs")) + (
            list((ROOT / "TESTS").glob("*.mjs")) if (ROOT / "TESTS").is_dir() else []
        )
        for cli in sorted(mjs_files):
            np = subprocess.run(
                ["node", "--check", str(cli)], capture_output=True, text=True, encoding="utf-8", errors="replace"
            )
            if np.returncode != 0:
                errors.append(f"{cli.relative_to(ROOT).as_posix()}: node syntax error: {(np.stderr or np.stdout).strip()}")

    if errors:
        print(f"VALIDATION FAILED ({len(errors)} error(s)):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("VALIDATION PASSED: 0 errors, 0 forbidden traces, 0 broken paths, 0 CLI verb drift, fresh manifests & inventory, all syntax OK.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
