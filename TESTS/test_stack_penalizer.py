#!/usr/bin/env python3
"""Hard-penalizer adversarial test suite for Kawsar-Stack scripts and hooks (stdlib unittest)."""

from __future__ import annotations

import base64
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "SCRIPTS"))

import _common  # noqa: E402
import doc_compress_check  # noqa: E402
import filemap  # noqa: E402
import media_verify  # noqa: E402
import submit_gate  # noqa: E402
import ui_audit  # noqa: E402
import watch_pr  # noqa: E402


def run_py(script: Path, args: list[str], cwd: Path | None = None, stdin_text: str | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-B", str(script), *args],
        cwd=str(cwd or ROOT),
        input=stdin_text,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
    )


def init_git_repo(repo: Path) -> None:
    for cmd in (
        ["git", "init"],
        ["git", "config", "user.email", "test@example.com"],
        ["git", "config", "user.name", "Test User"],
    ):
        subprocess.run(cmd, cwd=str(repo), check=True, capture_output=True)


def extract_fp_nonce(stdout: str) -> tuple[str, str]:
    m_fp = re.search(r"FINGERPRINT=([0-9a-f]+)", stdout)
    m_nc = re.search(r"NONCE=([0-9a-f]+)", stdout)
    assert m_fp and m_nc, f"Missing FINGERPRINT/NONCE in:\n{stdout}"
    return m_fp.group(1), m_nc.group(1)


class TestSecurityAndSubmitGate(unittest.TestCase):
    def test_verify_citation_blocks_path_traversal(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            repo = base / "repo"
            repo.mkdir()
            (repo / "app.py").write_text("x = 1\n", encoding="utf-8")
            outside = base / "secret.txt"
            outside.write_text("top-secret\n", encoding="utf-8")

            ok, err, _ = submit_gate.verify_citation("../secret.txt:1", repo, {"app.py": {1}}, set())
            self.assertFalse(ok)
            self.assertIn("outside repository", err.lower())

            if os.name != "nt":
                sym = repo / "escape.txt"
                sym.symlink_to(outside)
                ok2, err2, _ = submit_gate.verify_citation("escape.txt:1", repo, {"app.py": {1}}, set())
                self.assertFalse(ok2)
                self.assertIn("outside repository", err2.lower())

    def test_multi_language_fake_tests_and_skips_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            init_git_repo(repo)
            (repo / "README.md").write_text("# Demo\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=str(repo), check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "init"], cwd=str(repo), check=True, capture_output=True)

            # 1. Python tautology + zero-assert + skip
            (repo / "test_py.py").write_text(
                "import pytest\n\ndef test_tautology():\n    x = 5\n    assert x == x\n\n"
                "def test_empty():\n    y = 1 + 1\n\n"
                "@pytest.mark.skip(reason='later')\ndef test_skipped():\n    assert 2 == 3\n",
                encoding="utf-8",
            )
            # 2. JS/TS zero-assert + skip
            (repo / "math.test.ts").write_text(
                "it('does nothing', () => {\n  const x = 1 + 2;\n});\n"
                "test.skip('ignored', () => { expect(1).toBe(1); });\n",
                encoding="utf-8",
            )
            # 3. Go zero-assert + t.Skip
            (repo / "calc_test.go").write_text(
                "package calc\nimport \"testing\"\nfunc TestNoop(t *testing.T) {\n\t_ = 1 + 2\n}\n"
                "func TestSkipped(t *testing.T) {\n\tt.Skip(\"later\")\n}\n",
                encoding="utf-8",
            )
            # 4. Rust zero-assert + #[ignore]
            (repo / "lib.rs").write_text(
                "#[test]\nfn fake_rust_test() {\n    let _x = 42;\n}\n"
                "#[test]\n#[ignore]\nfn ignored_rust_test() {\n    assert_eq!(1, 2);\n}\n",
                encoding="utf-8",
            )

            res = run_py(ROOT / "SCRIPTS" / "submit_gate.py", ["--repo", str(repo)])
            self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
            out = res.stdout
            self.assertIn("Tautological fake assertion", out)
            self.assertIn("Zero-assertion fake test 'test_empty'", out)
            self.assertIn("Zero-assertion JS/TS fake test 'does nothing'", out)
            self.assertIn("Zero-assertion Go fake test 'TestNoop'", out)
            self.assertIn("Zero-assertion Rust fake test 'fake_rust_test'", out)
            self.assertIn("Newly added skipped/ignored test", out)

    def test_blocks_lazy_truncation_stubs_and_trivial_check_cmd(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            init_git_repo(repo)
            (repo / "app.py").write_text("def run():\n    # ... existing code ...\n    raise NotImplementedError\n", encoding="utf-8")
            res = run_py(ROOT / "SCRIPTS" / "submit_gate.py", ["--repo", str(repo)])
            self.assertEqual(res.returncode, 1)
            self.assertIn("Lazy truncation stub", res.stdout)

            # Fix app.py and test trivial --check-cmd rejection + false-green rejection
            (repo / "app.py").write_text("def run(x: int) -> int:\n    return x + 1\n", encoding="utf-8")
            res_noop = run_py(ROOT / "SCRIPTS" / "submit_gate.py", ["--repo", str(repo), "--check-cmd", "true"])
            self.assertEqual(res_noop.returncode, 1)
            self.assertIn("REJECTED trivial no-op command", res_noop.stdout)

            res_fg = run_py(
                ROOT / "SCRIPTS" / "submit_gate.py",
                ["--repo", str(repo), "--check-cmd", f'{sys.executable} -c "print(\'0 passed (bun test)\')" && echo bun test >/dev/null'],
            )
            self.assertEqual(res_fg.returncode, 1)
            self.assertIn("FALSE-GREEN", res_fg.stdout)

    def test_warns_on_overwrite_risk(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            init_git_repo(repo)
            orig = "\n".join(
                [
                    "export function handleAlpha() { return 1; }",
                    "export function handleBeta() { return 2; }",
                    "export function handleGamma() { return 3; }",
                    *[f"const line_{i} = {i};" for i in range(30)],
                    "window.addEventListener('click', handleAlpha);",
                    "window.addEventListener('keydown', handleBeta);",
                ]
            ) + "\n"
            (repo / "widget.js").write_text(orig, encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=str(repo), check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "init"], cwd=str(repo), check=True, capture_output=True)

            # Accidentally overwrite >60% of file and drop exports & listeners
            (repo / "widget.js").write_text("export function handleAlpha() { return 10; }\n", encoding="utf-8")
            res = run_py(ROOT / "SCRIPTS" / "submit_gate.py", ["--repo", str(repo)])
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("[OVERWRITE RISK]", res.stdout)
            self.assertIn("handleBeta", res.stdout)

    def test_stdin_heredoc_audit_apostrophes_in_repo_file_spaces_and_stop_hook(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            init_git_repo(repo)
            (repo / "base.txt").write_text("init\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=str(repo), check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "init"], cwd=str(repo), check=True, capture_output=True)

            # File with spaces in name + >10 lines (Tier 2)
            spaced = repo / "my service module.py"
            spaced.write_text(
                "\n".join([f"def compute_{i}(x: int) -> int:\n    return x + {i}" for i in range(6)]) + "\n",
                encoding="utf-8",
            )

            # Stop hook must block before gate passes and mention --double-confirm
            stop_before = run_py(ROOT / "HOOKS" / "ks-stop-hook.py", ["--repo", str(repo)])
            self.assertEqual(stop_before.returncode, 2)
            self.assertIn("--double-confirm", stop_before.stderr)

            # Pass 1 records nonce and prints heredoc template
            p1 = run_py(ROOT / "SCRIPTS" / "submit_gate.py", ["--repo", str(repo), "--double-confirm"])
            self.assertEqual(p1.returncode, 3, p1.stdout + p1.stderr)
            self.assertIn("--audit - <<'EOF'", p1.stdout)
            fp, nonce = extract_fp_nonce(p1.stdout)

            # Non-dict JSON rejected cleanly (no crash)
            bad = run_py(
                ROOT / "SCRIPTS" / "submit_gate.py",
                ["--repo", str(repo), "--double-confirm", "--audit-json", "[1, 2, 3]"],
            )
            self.assertEqual(bad.returncode, 3)
            self.assertIn("must be a JSON object", bad.stderr)

            # Build valid receipt WITH apostrophes (don't / user's) and test --audit - (stdin)
            receipt = {
                "fingerprint": fp,
                "nonce": nonce,
                "requirements_checked": ["Spaced python module executes compute_0..compute_5 accurately"],
                "test_engineer": {
                    "verdict": "PASS",
                    "summary": "Verified compute_0 through compute_5 don't fail on negative zero or large integers.",
                    "citations": ["my service module.py:1"],
                    "probes_run": [{"case": "compute_0(-100)", "observed": "returned -100 cleanly"}],
                },
                "qa_product": {
                    "verdict": "PASS",
                    "summary": "Confirmed user's spaced filename handles imports and returns exact integer offsets.",
                    "citations": ["my service module.py:3"],
                },
                "cold_reviewer": {
                    "verdict": "PASS",
                    "summary": "Inspected raw diff across all six pure helpers with zero dead code or symptom patches.",
                    "citations": ["my service module.py:5"],
                },
            }

            # Also verify --audit audit.json INSIDE the repo does NOT break fingerprint!
            audit_file = repo / "audit.json"
            audit_file.write_text(json.dumps(receipt), encoding="utf-8")
            p2_file = run_py(
                ROOT / "SCRIPTS" / "submit_gate.py",
                ["--repo", str(repo), "--double-confirm", "--audit", str(audit_file)],
            )
            self.assertEqual(p2_file.returncode, 0, p2_file.stdout + p2_file.stderr)
            self.assertIn(f"KS-GATE-PASS:{fp}:{nonce}", p2_file.stdout)
            audit_file.unlink()

            # Stop hook MUST now pass!
            stop_after = run_py(ROOT / "HOOKS" / "ks-stop-hook.py", ["--repo", str(repo)])
            self.assertEqual(stop_after.returncode, 0, stop_after.stdout + stop_after.stderr)

            # Re-test Pass 1 -> Pass 2 via stdin (`--audit -`) AND `--audit-b64`
            p1_b = run_py(ROOT / "SCRIPTS" / "submit_gate.py", ["--repo", str(repo), "--double-confirm"])
            fp2, nonce2 = extract_fp_nonce(p1_b.stdout)
            receipt["fingerprint"] = fp2
            receipt["nonce"] = nonce2
            p2_stdin = run_py(
                ROOT / "SCRIPTS" / "submit_gate.py",
                ["--repo", str(repo), "--double-confirm", "--audit", "-"],
                stdin_text=json.dumps(receipt),
            )
            self.assertEqual(p2_stdin.returncode, 0, p2_stdin.stdout + p2_stdin.stderr)

            p1_c = run_py(ROOT / "SCRIPTS" / "submit_gate.py", ["--repo", str(repo), "--double-confirm"])
            fp3, nonce3 = extract_fp_nonce(p1_c.stdout)
            receipt["fingerprint"] = fp3
            receipt["nonce"] = nonce3
            b64 = base64.b64encode(json.dumps(receipt).encode("utf-8")).decode("ascii")
            p2_b64 = run_py(
                ROOT / "SCRIPTS" / "submit_gate.py",
                ["--repo", str(repo), "--double-confirm", "--audit-b64", b64],
            )
            self.assertEqual(p2_b64.returncode, 0, p2_b64.stdout + p2_b64.stderr)

    def test_eliminates_false_positives_and_staged_blob_isolation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            init_git_repo(repo)
            (repo / "reproduce.py").write_text("# eval(x) is just a comment\nCLS = 'sk-layout-container-wrapper-primary'\n", encoding="utf-8")
            (repo / "temp_sensor.py").write_text("def read_temp():\n    return 21.5\n", encoding="utf-8")
            (repo / "matcher.js").write_text("export function find(re, s) { return re.exec(s); }\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=str(repo), check=True, capture_output=True)

            # Put a syntax error ONLY in unstaged working tree; --staged must inspect the clean index blob!
            (repo / "temp_sensor.py").write_text("def read_temp(:\n    broken syntax\n", encoding="utf-8")
            res_staged = run_py(ROOT / "SCRIPTS" / "submit_gate.py", ["--repo", str(repo), "--staged"])
            self.assertEqual(res_staged.returncode, 0, res_staged.stdout + res_staged.stderr)
            self.assertNotIn("Scratch/repro", res_staged.stdout)
            self.assertNotIn("Potential hardcoded secret", res_staged.stdout)
            self.assertNotIn("Security sink", res_staged.stdout)

    def test_empty_micro_proof_handled_cleanly(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            init_git_repo(repo)
            (repo / "a.py").write_text("x = 1\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=str(repo), check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "init"], cwd=str(repo), check=True, capture_output=True)
            (repo / "a.py").write_text("x = 2\n", encoding="utf-8")

            res = run_py(ROOT / "SCRIPTS" / "submit_gate.py", ["--repo", str(repo), "--double-confirm", "--micro-proof", "   "])
            self.assertEqual(res.returncode, 3)
            self.assertIn("empty value", res.stderr.lower())


class TestUIAuditAndDocCompress(unittest.TestCase):
    def test_ui_audit_inside_build_parent_dir_and_tsx_and_na(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            # Parent dir literally named "build" must NOT cause 0 files scanned!
            app_dir = base / "build" / "my-app"
            app_dir.mkdir(parents=True)
            (app_dir / "index.html").write_text(
                '<html><head><meta name="viewport" content="width=device-width, user-scalable=no"></head>'
                '<body><img src="x.png"><canvas id="c"></canvas>'
                '<style>.grid{grid-template-columns:280px minmax(0, 1fr) 280px;} button:focus{outline:none;}</style>'
                '</body></html>',
                encoding="utf-8",
            )
            (app_dir / "App.tsx").write_text(
                'export function App() { return <div className="bg-gradient-to-r from-indigo-500 to-blue-500">Unlock your potential</div>; }\n',
                encoding="utf-8",
            )
            res = ui_audit.audit_target(app_dir)
            self.assertEqual(res["files_scanned"]["html"], 1)
            self.assertEqual(res["files_scanned"]["components"], 1)
            self.assertIsNotNone(res["craft_score_10"])
            blockers = " ".join(res["blockers"])
            warnings = " ".join(res["warnings"])
            self.assertIn("user-scalable=no", blockers)
            self.assertIn("outline: none", blockers)
            self.assertIn("purple-blue", warnings.lower())
            self.assertIn("squeezed", warnings.lower())
            self.assertIn("stock ai marketing copy", warnings.lower())

            # Non-UI dir returns N/A (not false 10/10)
            py_dir = base / "backend"
            py_dir.mkdir()
            (py_dir / "api.py").write_text("print('ok')\n", encoding="utf-8")
            res_na = ui_audit.audit_target(py_dir)
            self.assertEqual(res_na["status"], "N/A")
            self.assertIsNone(res_na["craft_score_10"])

    def test_doc_compress_check_pass_and_rejections(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            orig = d / "orig.md"
            good = d / "good.md"
            bad_num = d / "bad_num.md"
            bad_code = d / "bad_code.md"
            secret_file = d / ".env.md"

            orig.write_text(
                "---\nid: demo\n---\n\n# Architecture Guide\n\n"
                "This very verbose explanatory paragraph basically describes how the `ks-run gate` tool "
                "validates all 25 commands inside `COMMANDS/ks-mode.md` using https://example.com/docs "
                "and ensures that every single step is checked thoroughly before shipping.\n\n"
                "```bash\nks-run gate --double-confirm\n```\n",
                encoding="utf-8",
            )
            good.write_text(
                "---\nid: demo\n---\n\n# Architecture Guide\n\n"
                "`ks-run gate` validates 25 commands in `COMMANDS/ks-mode.md` (https://example.com/docs).\n\n"
                "```bash\nks-run gate --double-confirm\n```\n",
                encoding="utf-8",
            )
            bad_num.write_text(good.read_text(encoding="utf-8").replace("25", "24"), encoding="utf-8")
            bad_code.write_text(good.read_text(encoding="utf-8").replace("ks-run gate", "ks-run lint"), encoding="utf-8")
            secret_file.write_text(orig.read_text(encoding="utf-8"), encoding="utf-8")

            r_ok = doc_compress_check.verify_compression(orig, good)
            self.assertEqual(r_ok["status"], "PASS", r_ok)
            self.assertGreater(r_ok["saved_pct"], 0)

            r_num = doc_compress_check.verify_compression(orig, bad_num)
            self.assertEqual(r_num["status"], "FAIL")

            r_code = doc_compress_check.verify_compression(orig, bad_code)
            self.assertEqual(r_code["status"], "FAIL")

            r_sec = doc_compress_check.verify_compression(secret_file, good)
            self.assertEqual(r_sec["status"], "FAIL")

            r_same = doc_compress_check.verify_compression(orig, orig)
            self.assertEqual(r_same["status"], "FAIL")


class TestOtherScriptsPenalizer(unittest.TestCase):
    def test_ks_lookup_combined_detect_stack_and_query_json(self) -> None:
        res = run_py(ROOT / "SCRIPTS" / "ks_lookup.py", ["--detect-stack", str(ROOT), "ui arena", "--json"])
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertIn("recommended", data)
        self.assertIn("results", data)
        self.assertTrue(len(data["recommended"]) > 0)
        self.assertTrue(len(data["results"]) > 0)

    def test_frontmatter_linear_time_and_apostrophes(self) -> None:
        t0 = time.monotonic()
        fm = _common.parse_frontmatter(
            '---\ntriggers: ["don\'t panic", \'a, b\', plain]\n'
            f'evil: [{"a, " * 80}"unclosed]\n---\nBody\n'
        )
        elapsed = time.monotonic() - t0
        self.assertLess(elapsed, 0.25)
        self.assertEqual(fm["triggers"], ["don't panic", "a, b", "plain"])

    def test_filemap_rust_lifetimes_and_go_backticks(self) -> None:
        rs_lines = ["fn parse<'a>(s: &'a str) -> &'a str {"] + [f"    let _v{i} = s;" for i in range(15)] + ["    s", "}"]
        rs_out = "\n".join(filemap.elide_braced(rs_lines, min_body=5, ext=".rs"))
        self.assertIn("elided lines", rs_out)

        go_lines = ["func query() string {", "    q := `SELECT {not a brace}", "    FROM users`"] + ["    _ = q"] * 10 + ["    return q", "}"]
        go_out = "\n".join(filemap.elide_braced(go_lines, min_body=5, ext=".go"))
        self.assertIn("elided lines", go_out)

    def test_media_verify_handles_bool_and_non_dict(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p1 = Path(td) / "bools.json"
            p1.write_text(json.dumps([{"text": "hi", "start": True, "end": 2}]), encoding="utf-8")
            errs1 = media_verify.check_captions(p1, None)
            self.assertTrue(any("numeric start/end" in e for e in errs1))

            p2 = Path(td) / "str.json"
            p2.write_text(json.dumps("not-a-list"), encoding="utf-8")
            errs2 = media_verify.check_captions(p2, None)
            self.assertTrue(any("must be a list or object" in e for e in errs2))

    def test_watch_pr_rejects_draft_blocked_and_empty_checks(self) -> None:
        green_rollup = [{"name": "CI", "status": "COMPLETED", "conclusion": "SUCCESS"}]
        rc_draft, _, _, _ = watch_pr.evaluate_poll(
            {"state": "OPEN", "isDraft": True, "mergeStateStatus": "CLEAN", "reviewDecision": "APPROVED", "statusCheckRollup": green_rollup},
            "ready",
            None,
            None,
        )
        self.assertIsNone(rc_draft)

        rc_blocked, _, _, _ = watch_pr.evaluate_poll(
            {"state": "OPEN", "isDraft": False, "mergeStateStatus": "BLOCKED", "reviewDecision": "", "statusCheckRollup": green_rollup},
            "ready",
            None,
            None,
        )
        self.assertIsNone(rc_blocked)

        rc_empty, _, _, _ = watch_pr.evaluate_poll(
            {"state": "OPEN", "isDraft": False, "mergeStateStatus": "CLEAN", "reviewDecision": "APPROVED", "statusCheckRollup": []},
            "ready",
            None,
            None,
        )
        self.assertIsNone(rc_empty)

        rc_ready, msg, _, _ = watch_pr.evaluate_poll(
            {"state": "OPEN", "isDraft": False, "mergeStateStatus": "CLEAN", "reviewDecision": "APPROVED", "statusCheckRollup": green_rollup},
            "ready",
            None,
            None,
        )
        self.assertEqual(rc_ready, 0)
        self.assertIn("ready", msg)


if __name__ == "__main__":
    unittest.main(verbosity=2)
