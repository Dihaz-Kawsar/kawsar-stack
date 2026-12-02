#!/usr/bin/env node
/**
 * Cross-platform CLI & installer torture tests for bin/ks-run.mjs and bin/kawsar-stack.mjs.
 * Runs via `node TESTS/test_cli_runner.mjs` with zero external dependencies.
 */

import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT = path.resolve(__dirname, "..");
const KS_RUN = path.join(ROOT, "bin", "ks-run.mjs");
const KS_CLI = path.join(ROOT, "bin", "kawsar-stack.mjs");
const IS_WIN = process.platform === "win32";

let passed = 0;
function test(name, fn) {
  try {
    fn();
    passed += 1;
    console.log(`  PASS: ${name}`);
  } catch (err) {
    console.error(`  FAIL: ${name}\n    ${err.stack || err.message}`);
    process.exitCode = 1;
  }
}

function runNode(script, args, extraEnv = {}, cwd = ROOT) {
  return spawnSync(process.execPath, [script, ...args], {
    cwd,
    env: { ...process.env, ...extraEnv },
    encoding: "utf8",
    timeout: 30000,
    windowsHide: true,
  });
}

console.log("=== Kawsar-Stack CLI & Runner Torture Suite ===");

test("symlinked ks-run executes instead of silent exit 0", () => {
  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), "ks-symlink-"));
  try {
    const linkPath = path.join(tmpDir, "ks-run");
    let created = false;
    try {
      fs.symlinkSync(KS_RUN, linkPath, "file");
      created = true;
    } catch {
      if (!IS_WIN) throw new Error("Failed to create symlink on POSIX");
    }
    const target = created ? linkPath : KS_RUN;
    const res = runNode(target, ["--help"], {}, tmpDir);
    assert.equal(res.status, 0, res.stderr);
    assert.match(res.stdout, /ks-run - Cross-platform Kawsar-Stack tool runner/);
    assert.match(res.stdout, /doc-compress/);

    const res2 = runNode(target, ["lookup", "--detect-stack", ROOT, "ui arena"], {}, tmpDir);
    assert.equal(res2.status, 0, res2.stderr);
    assert.match(res2.stdout, /ks-design|ks-build/);
  } finally {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }
});

test("ks-run blocks path traversal outside SCRIPTS/ and HOOKS/", () => {
  const r1 = runNode(KS_RUN, ["../../../tmp/evil.py"]);
  assert.equal(r1.status, 2);
  assert.match(r1.stderr, /Refused unsafe script path/);

  const r2 = runNode(KS_RUN, ["/etc/passwd.py"]);
  assert.equal(r2.status, 2);
  assert.match(r2.stderr, /Refused unsafe script path/);
});

test("pure-Node fallbacks (KAWSAR_FORCE_NO_PYTHON=1) work for lookup, dispatch, and gate", () => {
  const env = { KAWSAR_FORCE_NO_PYTHON: "1" };

  const rLook = runNode(KS_RUN, ["lookup", "--detect-stack", ROOT, "ui arena", "--json"], env);
  assert.equal(rLook.status, 0, rLook.stderr);
  const lookJson = JSON.parse(rLook.stdout);
  assert.equal(lookJson.mode, "node-fallback");
  assert.ok(Array.isArray(lookJson.recommended) && lookJson.recommended.length > 0);
  assert.ok(Array.isArray(lookJson.results) && lookJson.results.length > 0);

  const rList = runNode(KS_RUN, ["lookup", "--list", "command", "--json"], env);
  assert.equal(rList.status, 0, rList.stderr);
  const listJson = JSON.parse(rList.stdout);
  assert.equal(listJson.entries.length, 25, `expected 25 commands, got ${listJson.entries.length}`);

  // Flag BEFORE command name + agents included in --bundle
  const rDisp = runNode(KS_RUN, ["dispatch", "--bundle", "ks-build"], env);
  assert.equal(rDisp.status, 0, rDisp.stderr);
  assert.match(rDisp.stdout, /===== AGENTS:/);

  // Node gate scans dirty git repo without --files and catches tautology + stub
  const tmpRepo = fs.mkdtempSync(path.join(os.tmpdir(), "ks-node-gate-"));
  try {
    spawnSync("git", ["init"], { cwd: tmpRepo, stdio: "ignore" });
    fs.writeFileSync(path.join(tmpRepo, "bad_test.py"), "def test_fake():\n    assert True\n", "utf8");
    const rGate = runNode(KS_RUN, ["gate", "--repo", tmpRepo], env);
    assert.equal(rGate.status, 1);
    assert.match(rGate.stderr, /Tautological fake test/);
  } finally {
    fs.rmSync(tmpRepo, { recursive: true, force: true });
  }
});

test("installer rejects unknown CLI flags and missing values", () => {
  const r1 = runNode(KS_CLI, ["--definitely-unknown-flag"]);
  assert.equal(r1.status, 2);
  assert.match(r1.stderr, /Unknown option/);

  const r2 = runNode(KS_CLI, ["--mode"]);
  assert.equal(r2.status, 2);
  assert.match(r2.stderr, /requires a value/);
});

test("Antigravity 25-skill de-clutter, scoped legacy cleanup, OpenCode rules wiring, and safe quoting", () => {
  const tmpBase = fs.mkdtempSync(path.join(os.tmpdir(), "ks-inst-"));
  // Include a shell metacharacter '$' in home dir name on POSIX to prove single-quoting prevents expansion
  const fakeHome = path.join(tmpBase, IS_WIN ? "user home" : "user$home");
  fs.mkdirSync(fakeHome, { recursive: true });

  const env = {
    KAWSAR_HOME_OVERRIDE: fakeHome,
    XDG_CONFIG_HOME: path.join(fakeHome, ".config"),
    APPDATA: path.join(fakeHome, ".config"),
  };

  try {
    // Pre-create a user-owned ks-* file in legacy dir to prove scoped cleanup NEVER deletes it
    const legacyDir = path.join(fakeHome, ".gemini", "antigravity", "skills");
    fs.mkdirSync(legacyDir, { recursive: true });
    const userFile = path.join(legacyDir, "ks-my-personal-notes.md");
    fs.writeFileSync(userFile, "# keep me\n", "utf8");

    // Pre-create OpenCode config with existing user settings
    const ocDir = path.join(fakeHome, ".config", "opencode");
    fs.mkdirSync(ocDir, { recursive: true });
    const ocCfgPath = path.join(ocDir, "opencode.json");
    fs.writeFileSync(ocCfgPath, JSON.stringify({ theme: "custom", mcp: { demo: { enabled: true } } }, null, 2), "utf8");

    const rInst = runNode(KS_CLI, ["--harnesses", "antigravity,opencode", "--mode", "copy"], env);
    assert.equal(rInst.status, 0, rInst.stdout + rInst.stderr);

    // 1. User custom file preserved
    assert.ok(fs.existsSync(userFile), "Scoped legacy cleanup must not delete user-owned ks-* files");

    // 2. Antigravity has EXACTLY 25 clean /ks-* command-skills and concise descriptions
    const agySkillsDir = path.join(fakeHome, ".gemini", "config", "skills");
    const agySkills = fs.readdirSync(agySkillsDir).sort();
    assert.equal(agySkills.length, 25, `Expected 25 clean Antigravity command-skills, got ${agySkills.length}: ${agySkills.join(", ")}`);
    const designSkill = fs.readFileSync(path.join(agySkillsDir, "ks-design", "SKILL.md"), "utf8");
    assert.doesNotMatch(designSkill, /Use when the user invokes/);

    // 3. Antigravity plugin rules compiled with Two-Track Switch & KS-CONCISE
    const agyRules = fs.readFileSync(
      path.join(fakeHome, ".gemini", "config", "plugins", "kawsar-stack", "rules", "AGENTS.md"),
      "utf8"
    );
    assert.match(agyRules, /Two-Track Switch/);
    assert.match(agyRules, /KS-CONCISE/);

    // 4. OpenCode opencode.json preserved user keys AND wired opencode-rules.md into instructions
    const ocCfg = JSON.parse(fs.readFileSync(ocCfgPath, "utf8"));
    assert.equal(ocCfg.theme, "custom");
    assert.deepEqual(ocCfg.mcp, { demo: { enabled: true } });
    assert.ok(Array.isArray(ocCfg.instructions) && ocCfg.instructions.some((p) => p.endsWith("opencode-rules.md")));
    assert.ok(fs.existsSync(ocCfg.instructions[0]));

    // 5. env.sh uses single quotes (safe against $home expansion)
    const envSh = fs.readFileSync(path.join(fakeHome, ".kawsar-stack", "env.sh"), "utf8");
    assert.match(envSh, /^export KAWSAR_STACK_DIR='[^']+'$/m);

    // 6. Uninstall restores OpenCode opencode.json cleanly and removes ~/.kawsar-stack
    const rUninst = runNode(KS_CLI, ["--uninstall"], env);
    assert.equal(rUninst.status, 0, rUninst.stdout + rUninst.stderr);
    const ocAfter = JSON.parse(fs.readFileSync(ocCfgPath, "utf8"));
    assert.equal(ocAfter.theme, "custom");
    assert.equal(ocAfter.instructions, undefined);
    assert.ok(!fs.existsSync(path.join(fakeHome, ".kawsar-stack")));
  } finally {
    fs.rmSync(tmpBase, { recursive: true, force: true });
  }
});

console.log(`\nCLI Runner Torture Suite: ${passed} passed.`);
