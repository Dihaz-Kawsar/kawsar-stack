#!/usr/bin/env python3
"""Anti-fake pre-completion verification gate with diff-computed risk tiers, nonce lock, check execution, and 3-persona audit verification."""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import secrets
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import (  # noqa: E402
    MANIFESTS_DIR,
    ROOT,
    git_toplevel_checked,
    parse_unified_diff_added,
    run_git,
    safe_relpath,
)
from lint_edit_check import check_file as lint_check_file  # noqa: E402

SCRATCH_RE = re.compile(
    r"(^|/)(repro[^/]*|tmp_[^/]*|temp_[^/]*|debug_[^/]*|scratch_[^/]*|.*\.bak|.*\.orig|.*\.tmp|.*\.sw[po]|.*\.rej|\.DS_Store|.*\.pyc)$",
    re.I,
)
TEST_PATH_RE = re.compile(r"(^|/|_)tests?($|/|_|\.)|\.spec\.", re.I)
DOC_EXTS = {".md", ".txt", ".rst", ".adoc", ".license", ".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp"}
DOC_NAMES = {"license", "changelog", "readme", "notice", "authors", ".gitignore", ".editorconfig"}
SENSITIVE_PATH_RE = re.compile(r"(^|/)(auth|security|crypto|token|secret|db|migrat|sql|hook|ci|\.github|scripts|bin)(/|_|\.|-|$)", re.I)
SECRET_RE = re.compile(
    r"(AKIA[0-9A-Z]{16}|sk-(?:proj|ant)?-?[A-Za-z0-9_-]{20,}|github_pat_[A-Za-z0-9_]{20,}|"
    r"gh[pousr]_[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{35}|"
    r"(?:sk|rk)_live_[A-Za-z0-9]{16,}|-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----)"
)
CONFLICT_RE = re.compile(r"^(<<<<<<<\s|=======\s*$|>>>>>>>\s)")
DEBUG_RE = re.compile(
    r"(?:^|[^A-Za-z0-9_])(?:breakpoint\s*\(|pdb\.set_trace\s*\(|ipdb\.set_trace\s*\(|import\s+pdb\b|"
    r"debugger\s*;|console\.(?:log|debug)\s*\(|dbg!\s*\(|print\s*\(\s*[fFrR]?['\"]DEBUG)"
)
SYMPTOM_PATCH_RE = re.compile(
    r"(?:#\s*noqa\b|@ts-ignore\b|@ts-nocheck\b|\bas\s+any\b|except\s*:\s*pass\b|except\s+Exception\s*:\s*pass\b)"
)
TAUTOLOGY_TEST_RE = re.compile(
    r"(?:^\s*assert\s+True\b|^\s*assert\s+1\s*==\s*1\b|expect\s*\(\s*true\s*\)\s*\.toBe\s*\(\s*true\s*\)|"
    r"assert\.ok\s*\(\s*true\s*\)|assert\.equal\s*\(\s*1\s*,\s*1\s*\)|assertTrue\s*\(\s*True\s*\))"
)
VULN_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\b(?:eval|exec)\s*\(|new\s+Function\s*\("), "dynamic code execution (eval/exec/Function)"),
    (re.compile(r"subprocess\.[^#\n]*shell\s*=\s*True|\bos\.system\s*\("), "shell injection sink (shell=True / os.system)"),
    (re.compile(r"\bpickle\.loads?\s*\(|\byaml\.load\s*\((?![^)]*SafeLoader)"), "unsafe deserialization (pickle/yaml.load)"),
    (re.compile(r"\bverify\s*=\s*False\b|rejectUnauthorized\s*:\s*false\b"), "disabled TLS certificate verification"),
    (re.compile(r"\.innerHTML\s*=\s*[^'\"]*[\+`]|\bdangerouslySetInnerHTML\b"), "DOM XSS sink (dynamic innerHTML)"),
]
JS_GO_RS_FUNC_RE = re.compile(r"^\s*(?:export\s+)?(?:async\s+)?(?:function|func|fn)\s+([A-Za-z_][A-Za-z0-9_]{3,})\s*\(")
IGNORED_FUNC_NAMES = {"main", "init", "setup", "teardown", "parse", "render", "handler", "index", "default"}

TEST_RUNNER_RE = re.compile(r"\b(pytest|unittest|jest|vitest|mocha|go\s+test|cargo\s+test|npm\s+test|pnpm\s+test|yarn\s+test|rspec|phpunit|dotnet\s+test)\b", re.I)
ZERO_TEST_RE = re.compile(r"(collected\s+0\s+items|ran\s+0\s+tests|\b0\s+passed\b|no\s+tests?\s+ran|no\s+test\s+files)", re.I)
POSITIVE_TEST_RE = re.compile(r"(\b[1-9]\d*\s+(?:passed|tests?\s+passed|passing|ok)\b|ran\s+[1-9]\d*\s+tests|tests?:\s*[1-9]\d*\s+passed)", re.I)

RUBBER_STAMP_RE = re.compile(r"^(lgtm|looks\s+good|all\s+good|no\s+issues?|verified|clean|passed|ok)\.?$", re.I)
CITATION_RE = re.compile(r"^(.+?):(\d+)$")


def scan_text_for_issues(rel: str, lines: list[tuple[int, str]], blockers: list[str], warnings: list[str]) -> None:
    is_test = bool(TEST_PATH_RE.search(rel))
    is_doc = Path(rel).suffix.lower() in DOC_EXTS
    for ln, text in lines:
        if SECRET_RE.search(text):
            blockers.append(f"Potential hardcoded secret/key at {rel}:{ln}")
        if CONFLICT_RE.match(text):
            blockers.append(f"Unresolved merge conflict marker at {rel}:{ln}")
        if DEBUG_RE.search(text):
            warnings.append(f"Debug statement at {rel}:{ln}: {text.strip()[:72]}")
        if SYMPTOM_PATCH_RE.search(text):
            warnings.append(f"Potential symptom patch / lint suppression at {rel}:{ln}: {text.strip()[:72]}")
        if is_test and TAUTOLOGY_TEST_RE.search(text):
            blockers.append(f"Fake/tautological test assertion at {rel}:{ln}: {text.strip()[:72]}")
        if not is_test and not is_doc:
            for vpat, vdesc in VULN_PATTERNS:
                if vpat.search(text):
                    warnings.append(f"Security sink ({vdesc}) at {rel}:{ln} - verify input safety")


def check_fake_tests(paths: list[Path], toplevel: Path) -> list[str]:
    """Detect Python test functions with zero assertions/verification calls (fake unit tests)."""
    issues: list[str] = []
    for p in paths:
        if not p.is_file() or p.suffix.lower() != ".py" or p.stat().st_size > 500_000:
            continue
        rel = safe_relpath(p, toplevel)
        if not TEST_PATH_RE.search(rel):
            continue
        try:
            tree = ast.parse(p.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
                has_assert = False
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Assert):
                        has_assert = True
                        break
                    if isinstance(sub, ast.Call):
                        fn = sub.func
                        fname = fn.attr if isinstance(fn, ast.Attribute) else (fn.id if isinstance(fn, ast.Name) else "")
                        if re.search(r"^(assert|check|verify|expect|fail|raises)", fname, re.I):
                            has_assert = True
                            break
                if not has_assert:
                    issues.append(f"Zero-assertion fake test '{node.name}' at {rel}:{node.lineno}")
    return issues


def check_duplicate_helpers(paths: list[Path], toplevel: Path) -> list[str]:
    fn_locations: dict[str, list[str]] = defaultdict(list)
    for p in paths:
        if not p.is_file() or p.stat().st_size > 500_000:
            continue
        rel = safe_relpath(p, toplevel)
        ext = p.suffix.lower()
        try:
            src = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if ext == ".py":
            try:
                tree = ast.parse(src)
            except SyntaxError:
                continue
            for node in tree.body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    name = node.name
                    if not name.startswith("_") and name not in IGNORED_FUNC_NAMES and len(name) >= 4:
                        fn_locations[name].append(f"{rel}:{node.lineno}")
        elif ext in {".js", ".ts", ".tsx", ".jsx", ".go", ".rs"}:
            for idx, line in enumerate(src.splitlines(), 1):
                m = JS_GO_RS_FUNC_RE.match(line)
                if m and m.group(1) not in IGNORED_FUNC_NAMES:
                    fn_locations[m.group(1)].append(f"{rel}:{idx}")

    dups: list[str] = []
    for name, locs in sorted(fn_locations.items()):
        unique_files = {loc.rsplit(":", 1)[0] for loc in locs}
        if len(unique_files) >= 2:
            dups.append(f"Duplicate helper name '{name}' across modified files: {', '.join(locs[:5])}")
    return dups


def _state_dir(toplevel: Path) -> Path:
    git_dir = toplevel / ".git"
    if git_dir.is_dir() and os.access(git_dir, os.W_OK):
        return git_dir
    return Path(tempfile.gettempdir())


def gate_state_path(toplevel: Path) -> Path:
    d = _state_dir(toplevel)
    if d.name == ".git":
        return d / "ks-gate-state.json"
    repo_hash = hashlib.sha256(str(toplevel).encode("utf-8")).hexdigest()[:12]
    return d / f"ks-submit-gate-{repo_hash}.json"


def verified_receipt_path(toplevel: Path) -> Path:
    d = _state_dir(toplevel)
    if d.name == ".git":
        return d / "ks-gate-verified.json"
    repo_hash = hashlib.sha256(str(toplevel).encode("utf-8")).hexdigest()[:12]
    return d / f"ks-gate-verified-{repo_hash}.json"


def compute_tree_fingerprint(toplevel: Path, status_out: str, diff_staged: str, diff_unstaged: str) -> str:
    """Hash status, staged/unstaged diffs, AND exact file contents of all untracked files."""
    h = hashlib.sha256()
    for chunk in (status_out, "\0", diff_staged, "\0", diff_unstaged):
        h.update(chunk.encode("utf-8", errors="replace"))
    for line in sorted(status_out.splitlines()):
        if line.startswith("?? ") and len(line) > 3:
            rel = line[3:].strip()
            fp = (toplevel / rel).resolve()
            h.update(f"\0UNTRACKED:{rel}\0".encode("utf-8", errors="replace"))
            if fp.is_file():
                try:
                    h.update(fp.read_bytes())
                except OSError:
                    h.update(b"<unreadable>")
    return h.hexdigest()[:16]


def detect_auto_context(touched_files: list[Path], toplevel: Path) -> dict[str, list[str]]:
    rules: list[str] = []
    packs: list[str] = []
    try:
        mappings = json.loads((MANIFESTS_DIR / "stack-mappings.json").read_text(encoding="utf-8")).get("stacks", {})
        reg = json.loads((MANIFESTS_DIR / "registry.json").read_text(encoding="utf-8")).get("entries", [])
        by_id = {e["id"]: str(ROOT / e["path"]) for e in reg}
    except Exception:
        return {"rules": [], "packs": []}

    exts = {p.suffix.lower() for p in touched_files}
    names = {p.name for p in touched_files}
    joined = " ".join(safe_relpath(p, toplevel).lower() for p in touched_files)

    seen_r: set[str] = set()
    seen_p: set[str] = set()
    stack_cfgs = mappings.values() if isinstance(mappings, dict) else mappings
    for s in stack_cfgs:
        hit = bool(exts & set(s.get("extensions", []))) or bool(names & set(s.get("files", [])))
        if not hit:
            continue
        for rid in s.get("rules", []):
            if rid not in seen_r and rid in by_id:
                seen_r.add(rid)
                rules.append(f"{rid} ({by_id[rid]})")
        for pid in s.get("packs", []):
            if pid not in seen_p and pid in by_id:
                seen_p.add(pid)
                packs.append(f"{pid} ({by_id[pid]})")

    keyword_packs = [
        (("auth", "jwt", "oauth", "crypto", "security", "secret", "csrf", "cors"), "pack-security-audit"),
        (("sql", "migrat", "schema", "postgres", "sqlite", "prisma"), "pack-databases"),
        (("docker", "k8s", "helm", "terraform", ".github/workflows"), "pack-devops-cloud"),
        (("bench", "profile", "perf", "latency"), "pack-performance"),
    ]
    for kws, pid in keyword_packs:
        if any(k in joined for k in kws) and pid not in seen_p and pid in by_id:
            seen_p.add(pid)
            packs.append(f"{pid} ({by_id[pid]})")

    return {"rules": rules, "packs": packs}


def compute_risk_tier(
    touched_files: list[Path],
    changed_lines_by_file: dict[str, set[int]],
    untracked_code_files: list[str],
    deleted_tests: list[str],
    toplevel: Path,
) -> tuple[int, str]:
    if not touched_files and not deleted_tests:
        return 0, "clean working tree"

    code_files: list[str] = []
    for p in touched_files:
        rel = safe_relpath(p, toplevel)
        if p.suffix.lower() in DOC_EXTS or p.name.lower() in DOC_NAMES:
            continue
        code_files.append(rel)

    if not code_files and not deleted_tests:
        return 0, "docs/non-executable files only"

    total_added = sum(len(v) for k, v in changed_lines_by_file.items() if k in code_files)
    touches_sensitive = any(SENSITIVE_PATH_RE.search(rel) for rel in code_files)

    if (
        len(code_files) == 1
        and total_added <= 10
        and not untracked_code_files
        and not deleted_tests
        and not touches_sensitive
    ):
        return 1, f"micro code edit ({code_files[0]}, {total_added} added line(s))"

    reasons = []
    if len(code_files) > 1:
        reasons.append(f"{len(code_files)} code files")
    if total_added > 10:
        reasons.append(f"{total_added} added lines")
    if untracked_code_files:
        reasons.append(f"{len(untracked_code_files)} new code file(s)")
    if deleted_tests:
        reasons.append("deleted test file(s)")
    if touches_sensitive:
        reasons.append("sensitive path touched")
    return 2, ", ".join(reasons) or "code change"


def run_check_commands(cmds: list[str], cwd: Path) -> tuple[list[str], list[dict[str, object]]]:
    errors: list[str] = []
    results: list[dict[str, object]] = []
    env = {
        **os.environ,
        "PAGER": "cat",
        "GIT_PAGER": "cat",
        "PIP_PROGRESS_BAR": "off",
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    for cmd in cmds:
        try:
            proc = subprocess.run(
                cmd,
                shell=True,
                cwd=str(cwd),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=120,
                env=env,
            )
        except subprocess.TimeoutExpired:
            errors.append(f"--check-cmd timed out after 120s: {cmd}")
            results.append({"cmd": cmd, "rc": 124, "ok": False})
            continue
        combined = (proc.stdout + "\n" + proc.stderr).strip()
        tail = "\n".join(combined.splitlines()[-8:])
        ok = proc.returncode == 0
        if not ok:
            errors.append(f"--check-cmd failed (rc={proc.returncode}): {cmd}\n    {tail}")
        elif TEST_RUNNER_RE.search(cmd) and ZERO_TEST_RE.search(combined) and not POSITIVE_TEST_RE.search(combined):
            ok = False
            errors.append(f"--check-cmd FALSE-GREEN (0 tests ran): {cmd}\n    {tail}")
        results.append({"cmd": cmd, "rc": proc.returncode, "ok": ok, "output_hash": hashlib.sha256(combined.encode()).hexdigest()[:12]})
    return errors, results


def _word_trigrams(text: str) -> set[tuple[str, str, str]]:
    words = re.findall(r"[a-z0-9_]+", text.lower())
    if len(words) < 3:
        return set()
    return {(words[i], words[i + 1], words[i + 2]) for i in range(len(words) - 2)}


def _jaccard(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def verify_citation(cit: str, toplevel: Path, changed_lines_by_file: dict[str, set[int]], new_files: set[str]) -> tuple[bool, str, bool]:
    """Return (valid_on_disk, error_msg, near_changed_hunk)."""
    m = CITATION_RE.match(cit.strip())
    if not m:
        return False, f"Invalid citation format '{cit}' (expected path:line)", False
    rel_str, ln_str = m.group(1).strip(), m.group(2)
    ln = int(ln_str)
    fp = (toplevel / rel_str).resolve()
    if not fp.is_file():
        return False, f"Cited file does not exist: {rel_str}", False
    lines = fp.read_text(encoding="utf-8", errors="replace").splitlines()
    if ln < 1 or ln > max(1, len(lines)):
        return False, f"Cited line out of range: {rel_str}:{ln} (file has {len(lines)} lines)", False
    norm_rel = safe_relpath(fp, toplevel)
    if norm_rel in new_files:
        return True, "", True
    changed = changed_lines_by_file.get(norm_rel, set())
    near = any(abs(ln - cln) <= 15 for cln in changed)
    return True, "", near


def validate_audit_receipt(
    receipt: dict[str, object],
    expected_fp: str,
    expected_nonce: str | None,
    toplevel: Path,
    changed_lines_by_file: dict[str, set[int]],
    new_files: set[str],
) -> list[str]:
    errs: list[str] = []
    if receipt.get("fingerprint") != expected_fp:
        errs.append(f"Audit fingerprint mismatch (expected {expected_fp}, got {receipt.get('fingerprint')!r})")
    if expected_nonce and receipt.get("nonce") != expected_nonce:
        errs.append(f"Audit nonce mismatch (expected {expected_nonce}, got {receipt.get('nonce')!r})")

    reqs = receipt.get("requirements_checked")
    if not isinstance(reqs, list) or not any(isinstance(r, str) and len(r.strip()) >= 8 for r in reqs):
        errs.append("Audit missing non-empty 'requirements_checked' list (map prompt constraints to proof)")

    persona_keys = ("test_engineer", "qa_product", "cold_reviewer")
    trigrams: dict[str, set] = {}
    has_changed = bool(changed_lines_by_file or new_files)

    for pkey in persona_keys:
        p = receipt.get(pkey)
        if not isinstance(p, dict):
            errs.append(f"Audit missing required persona object '{pkey}'")
            continue
        verdict = str(p.get("verdict", "")).upper()
        if verdict != "PASS":
            errs.append(f"Persona '{pkey}' verdict is '{verdict}' (must be PASS; fix defects before confirming)")
        findings = p.get("findings", [])
        if isinstance(findings, list) and any("BLOCKER" in str(f).upper() for f in findings):
            errs.append(f"Persona '{pkey}' has unresolved BLOCKER finding")

        summary = str(p.get("summary", "")).strip()
        tokens = set(re.findall(r"[a-z0-9_]{2,}", summary.lower()))
        if len(summary) < 35 or len(tokens) < 7 or RUBBER_STAMP_RE.match(summary):
            errs.append(f"Persona '{pkey}' summary is boilerplate/too short (>=35 chars, >=7 distinct terms required)")
        trigrams[pkey] = _word_trigrams(summary)

        cits = p.get("citations")
        if not isinstance(cits, list) or not cits:
            errs.append(f"Persona '{pkey}' must include >=1 'path:line' citation in 'citations'")
        else:
            any_near = False
            for c in cits:
                ok, cerr, near = verify_citation(str(c), toplevel, changed_lines_by_file, new_files)
                if not ok:
                    errs.append(f"Persona '{pkey}': {cerr}")
                if near:
                    any_near = True
            if has_changed and not any_near:
                errs.append(f"Persona '{pkey}' citations do not reference any changed hunk (+/-15 lines)")

        if pkey == "test_engineer":
            probes = p.get("probes_run")
            if not isinstance(probes, list) or not probes:
                errs.append("Persona 'test_engineer' must include >=1 adversarial probe in 'probes_run'")
            else:
                valid_probe = any(
                    isinstance(pr, dict) and len(str(pr.get("case", "")).strip()) >= 5 and len(str(pr.get("observed", "")).strip()) >= 3
                    for pr in probes
                )
                if not valid_probe:
                    errs.append("Persona 'test_engineer.probes_run' needs concrete {case, observed} entries")

    for i, k1 in enumerate(persona_keys):
        for k2 in persona_keys[i + 1 :]:
            if k1 in trigrams and k2 in trigrams and _jaccard(trigrams[k1], trigrams[k2]) > 0.65:
                errs.append(f"Personas '{k1}' and '{k2}' summaries are near-duplicates (copy-paste audit rejected)")

    return errs


def main() -> int:
    ap = argparse.ArgumentParser(description="Kawsar-Stack anti-fake pre-completion verification gate.")
    ap.add_argument("--repo", default=".", help="Target repository directory (default: .)")
    ap.add_argument("--files", nargs="*", help="Explicit files to scan (for non-git workspaces)")
    ap.add_argument("--staged", action="store_true", help="Check staged changes only (for pre-commit hooks)")
    ap.add_argument("--double-confirm", action="store_true", help="Enforce diff-computed Tier 0/1/2 Termius gate (exits 3 on Pass 1, 0 on verified Pass 2)")
    ap.add_argument("--check-cmd", action="append", default=[], help="Verification/test command executed directly by submit_gate.py (repeatable)")
    ap.add_argument("--audit", help="Path to JSON file containing 3-persona adversarial audit receipt")
    ap.add_argument("--audit-json", help="Inline JSON string containing 3-persona adversarial audit receipt")
    ap.add_argument("--micro-proof", help="Tier 1 micro-edit proof: '<path:line> <edge-case checked>'")
    ap.add_argument("--confirm-fingerprint", help="Stateless Pass-2 confirmation fingerprint (for ephemeral/read-only /tmp sandboxes)")
    ap.add_argument("--allow-test-delete", help="Explicit justification if deleting a test file is intentional")
    ap.add_argument("--quick", action="store_true", help="Skip printing checklist and auto-context")
    ap.add_argument("--warn-only", action="store_true", help="Exit 0 even if blockers are found (debugging only)")
    args = ap.parse_args()

    repo = Path(args.repo).resolve()
    toplevel, git_err = git_toplevel_checked(repo)
    if git_err:
        print(f"ERROR: git failed in {repo}: {git_err}", file=sys.stderr)
        return 2

    blockers: list[str] = []
    warnings: list[str] = []
    touched_files: set[Path] = set()
    changed_lines_by_file: dict[str, set[int]] = defaultdict(set)
    untracked_code_files: list[str] = []
    new_files: set[str] = set()
    deleted_tests: list[str] = []
    status_out = ""
    stat_staged = ""
    stat_unstaged = ""
    diff_staged = ""
    diff_unstaged = ""

    if toplevel is None:
        base = repo
        if not args.files:
            print(
                f"VERIFICATION_TIER: DEGRADED(no_git) - {repo} is not a git repo.\n"
                "Pass --files <modified_files...> (and --check-cmd) to run mechanical checks without git."
            )
            return 0
        for f in args.files:
            p = Path(f).resolve()
            if not p.is_file():
                blockers.append(f"Explicit --files target not found: {f}")
                continue
            rel = safe_relpath(p, base)
            touched_files.add(p)
            new_files.add(rel)
            if SCRATCH_RE.search(rel):
                blockers.append(f"Scratch/repro file present: {rel}")
            raw_lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
            scan_text_for_issues(rel, list(enumerate(raw_lines, 1)), blockers, warnings)
            changed_lines_by_file[rel].update(range(1, len(raw_lines) + 1))
        toplevel = base
        status_out = "\n".join(f"?? {safe_relpath(p, base)}" for p in sorted(touched_files))
    else:
        rc_st, status_out, err_st = run_git(["status", "--short", "-uall"], toplevel)
        if rc_st != 0:
            print(f"ERROR: git status failed: {err_st.strip()}", file=sys.stderr)
            return 2
        _, stat_staged, _ = run_git(["diff", "--cached", "--stat"], toplevel)
        rc_ds, diff_staged, err_ds = run_git(["diff", "--cached", "--unified=0", "--no-color"], toplevel)
        if rc_ds != 0:
            print(f"ERROR: git diff --cached failed: {err_ds.strip()}", file=sys.stderr)
            return 2

        if not args.staged:
            _, stat_unstaged, _ = run_git(["diff", "--stat"], toplevel)
            rc_du, diff_unstaged, err_du = run_git(["diff", "--unified=0", "--no-color"], toplevel)
            if rc_du != 0:
                print(f"ERROR: git diff failed: {err_du.strip()}", file=sys.stderr)
                return 2

        for line in status_out.splitlines():
            if len(line) < 4:
                continue
            x, y, path_str = line[0], line[1], line[3:].strip()
            if " -> " in path_str:
                path_str = path_str.split(" -> ", 1)[1].strip()
            full_p = (toplevel / path_str).resolve()

            is_staged = x not in {" ", "?"}
            is_untracked = (x == "?" and y == "?")
            if args.staged and not is_staged:
                continue

            if (is_untracked or is_staged) and SCRATCH_RE.search(path_str):
                blockers.append(f"Scratch/repro file present ({x}{y}): {path_str}")
            if TEST_PATH_RE.search(path_str):
                if x == "D" or (not args.staged and y == "D"):
                    deleted_tests.append(path_str)
                    if not args.allow_test_delete:
                        blockers.append(f"Test file deleted ({x}{y}): {path_str} (pass --allow-test-delete '<reason>' if intentional)")
                elif x in {"M", "A"} or (not args.staged and y == "M"):
                    warnings.append(f"Test file modified ({x}{y}): {path_str} - confirm intentional")

            if full_p.is_file():
                touched_files.add(full_p)
                norm_rel = safe_relpath(full_p, toplevel)
                if is_untracked or x == "A":
                    new_files.add(norm_rel)
                    if full_p.suffix.lower() not in DOC_EXTS and full_p.name.lower() not in DOC_NAMES:
                        untracked_code_files.append(norm_rel)
                if is_untracked and not args.staged and full_p.stat().st_size <= 500_000:
                    raw_lines = full_p.read_text(encoding="utf-8", errors="replace").splitlines()
                    scan_text_for_issues(path_str, list(enumerate(raw_lines, 1)), blockers, warnings)
                    changed_lines_by_file[norm_rel].update(range(1, len(raw_lines) + 1))

        for diff_text in (diff_staged, diff_unstaged):
            if not diff_text:
                continue
            for p, added_lines in parse_unified_diff_added(diff_text, toplevel).items():
                touched_files.add(p)
                rel = safe_relpath(p, toplevel)
                scan_text_for_issues(rel, added_lines, blockers, warnings)
                changed_lines_by_file[rel].update(ln for ln, _ in added_lines)

    warnings.extend(check_duplicate_helpers(sorted(touched_files), toplevel))
    blockers.extend(check_fake_tests(sorted(touched_files), toplevel))

    # Internal syntax & conflict-marker check on touched files
    for p in sorted(touched_files):
        rel = safe_relpath(p, toplevel)
        ln_filter = None if rel in new_files else (changed_lines_by_file.get(rel) or None)
        for iss in lint_check_file(p, ln_filter):
            blockers.append(f"Lint/syntax: {iss}")

    # Run any supplied --check-cmd verification commands
    check_results: list[dict[str, object]] = []
    if args.check_cmd:
        cmd_errs, check_results = run_check_commands(args.check_cmd, toplevel)
        blockers.extend(cmd_errs)

    tier, tier_reason = compute_risk_tier(
        sorted(touched_files), changed_lines_by_file, untracked_code_files, deleted_tests, toplevel
    )
    auto_ctx = detect_auto_context(sorted(touched_files), toplevel)

    print("=== Kawsar-Stack Submit Gate ===")
    print(f"Risk Tier: Tier {tier} ({tier_reason})")
    print("Git status:")
    print(status_out.strip() or "  (clean working tree)")
    if stat_staged.strip():
        print("\nStaged diff stat:")
        print(stat_staged.strip())
    if stat_unstaged.strip():
        print("\nUnstaged diff stat:")
        print(stat_unstaged.strip())

    if not args.quick and (auto_ctx["rules"] or auto_ctx["packs"]):
        print("\n[AUTO-CONTEXT] Applicable rules & packs for touched files:")
        for r in auto_ctx["rules"]:
            print(f"  - rule: {r}")
        for pk in auto_ctx["packs"]:
            print(f"  - pack: {pk}")
        hook_file = toplevel / ".git" / "hooks" / "pre-commit"
        if (toplevel / ".git").is_dir() and not hook_file.exists():
            print("  - hook: .git/hooks/pre-commit not installed (optional: ks-run install --hook-repo .)")

    if blockers:
        print("\n[BLOCKERS]:")
        for b in blockers:
            print(f"  - {b}")
    if warnings:
        print("\n[WARNINGS]:")
        for w in warnings:
            print(f"  - {w}")

    if not args.quick:
        print(
            "\n=== Mandatory 3-Perspective Outsider Audit ===\n"
            "  1. Test Engineer:       Edge/empty/malformed inputs, failure paths, idempotency, >0 tests green\n"
            "  2. QA/Product Engineer: Prompt constraints verified through public entrypoint, clear errors, no missing states\n"
            "  3. Cold Code Reviewer:  Minimal diff, root cause fixed, DRY (no duplicated helpers), zero symptom patches"
        )

    state_file = gate_state_path(toplevel)
    if blockers and not args.warn_only:
        state_file.unlink(missing_ok=True)
        return 1

    if args.double_confirm:
        fp = compute_tree_fingerprint(toplevel, status_out, diff_staged, diff_unstaged)

        # Tier 0 (docs only): instant clean pass
        if tier == 0:
            nonce = secrets.token_hex(4)
            try:
                verified_receipt_path(toplevel).write_text(
                    json.dumps({"fingerprint": fp, "nonce": nonce, "tier": 0}, indent=2) + "\n", encoding="utf-8"
                )
            except OSError:
                pass
            print(f"\n[CONFIRMED] Tier 0 ({tier_reason}). KS-GATE-PASS:{fp}:{nonce}")
            return 0

        # Tier 1 (micro code edit): require real --check-cmd OR --micro-proof citing touched file:line
        if tier == 1:
            if args.check_cmd:
                nonce = secrets.token_hex(4)
                try:
                    verified_receipt_path(toplevel).write_text(
                        json.dumps({"fingerprint": fp, "nonce": nonce, "tier": 1, "checks": check_results}, indent=2) + "\n",
                        encoding="utf-8",
                    )
                except OSError:
                    pass
                print(f"\n[CONFIRMED] Tier 1 micro-edit verified via --check-cmd. KS-GATE-PASS:{fp}:{nonce}")
                return 0
            if args.micro_proof:
                parts = args.micro_proof.strip().split(None, 1)
                ok_cit, cerr, near = verify_citation(parts[0], toplevel, changed_lines_by_file, new_files)
                if ok_cit and near and len(parts) > 1 and len(parts[1].strip()) >= 12:
                    nonce = secrets.token_hex(4)
                    try:
                        verified_receipt_path(toplevel).write_text(
                            json.dumps({"fingerprint": fp, "nonce": nonce, "tier": 1, "micro_proof": args.micro_proof}, indent=2) + "\n",
                            encoding="utf-8",
                        )
                    except OSError:
                        pass
                    print(f"\n[CONFIRMED] Tier 1 micro-edit verified via --micro-proof. KS-GATE-PASS:{fp}:{nonce}")
                    return 0
                print(f"\n[REJECTED] Invalid --micro-proof: {cerr or 'cite changed path:line plus >=12 char verification note'}", file=sys.stderr)
                return 3
            print(
                f"\n[PENDING_CONFIRMATION] Tier 1 ({tier_reason}, FINGERPRINT={fp}).\n"
                "Re-run with --check-cmd \"<test cmd>\" OR --micro-proof \"<path:line> <verified behavior>\" to confirm exit 0."
            )
            return 3

        # Tier 2 (real code change): strict nonce-bound Pass 1 -> Pass 2 with anti-fake audit receipt
        prev_state: dict[str, object] = {}
        if state_file.is_file():
            try:
                prev_state = json.loads(state_file.read_text(encoding="utf-8"))
            except Exception:
                prev_state = {}

        prev_fp = str(prev_state.get("fingerprint", ""))
        prev_nonce = str(prev_state.get("nonce", ""))
        stateless_match = bool(args.confirm_fingerprint and args.confirm_fingerprint == fp)

        if prev_fp != fp and not stateless_match:
            nonce = secrets.token_hex(6)
            state_payload = {
                "fingerprint": fp,
                "nonce": nonce,
                "tier": tier,
                "rules": auto_ctx["rules"],
                "packs": auto_ctx["packs"],
            }
            try:
                state_file.write_text(json.dumps(state_payload, indent=2) + "\n", encoding="utf-8")
            except OSError:
                pass
            print(
                f"\n[PENDING_CONFIRMATION] Pass 1 recorded (Tier 2 | FINGERPRINT={fp} | NONCE={nonce}).\n"
                "Complete the 3-perspective outsider audit and execute real tests, then re-run Pass 2 with:\n"
                "  --double-confirm --check-cmd \"<test command>\" --audit-json '<json>'\n"
                "Required JSON keys: fingerprint, nonce, requirements_checked[],\n"
                "  test_engineer{verdict, summary, citations[path:line], probes_run[{case, observed}]},\n"
                "  qa_product{verdict, summary, citations[path:line]},\n"
                "  cold_reviewer{verdict, summary, citations[path:line]}"
            )
            return 3

        # Pass 2: mechanically verify audit receipt (blocks the 5ms double-tap exploit!)
        audit_raw = args.audit_json
        if args.audit:
            try:
                audit_raw = Path(args.audit).read_text(encoding="utf-8")
            except OSError as exc:
                print(f"\n[AUDIT_FAILED] Could not read --audit file: {exc}", file=sys.stderr)
                return 3

        if not audit_raw:
            print(
                f"\n[AUDIT_REQUIRED] Double-tap blocked (FINGERPRINT={fp} | NONCE={prev_nonce or 'stateless'}).\n"
                "Tier 2 Pass 2 requires --audit <file.json> or --audit-json '<json>' citing real changed file:line hunks "
                "(and --check-cmd \"<test cmd>\" when tests exist).",
                file=sys.stderr,
            )
            return 3

        try:
            receipt = json.loads(audit_raw)
        except json.JSONDecodeError as exc:
            print(f"\n[AUDIT_FAILED] Invalid JSON in audit receipt: {exc}", file=sys.stderr)
            return 3

        audit_errs = validate_audit_receipt(
            receipt,
            expected_fp=fp,
            expected_nonce=None if stateless_match else prev_nonce,
            toplevel=toplevel,
            changed_lines_by_file=changed_lines_by_file,
            new_files=new_files,
        )
        if audit_errs:
            print("\n[AUDIT_FAILED] Receipt rejected:", file=sys.stderr)
            for e in audit_errs:
                print(f"  - {e}", file=sys.stderr)
            return 3

        state_file.unlink(missing_ok=True)
        final_nonce = prev_nonce or str(receipt.get("nonce", "stateless"))
        try:
            verified_receipt_path(toplevel).write_text(
                json.dumps(
                    {
                        "fingerprint": fp,
                        "nonce": final_nonce,
                        "tier": tier,
                        "checks": check_results,
                        "audit": receipt,
                    },
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
        except OSError:
            pass
        print(f"\n[CONFIRMED] Tier 2 audit + checks verified. KS-GATE-PASS:{fp}:{final_nonce}")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
