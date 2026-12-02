#!/usr/bin/env node
/**
 * Cross-platform zero-dependency runner for Kawsar-Stack scripts.
 * Auto-resolves stack root without requiring KAWSAR_STACK_DIR, probes Python 3.9+
 * safely (avoiding Windows MS Store python3.exe stub), sets UTF-8 & PYTHONPATH,
 * and falls back to pure Node.js for lookup/dispatch/gate if Python is unavailable.
 */

import { spawnSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const PKG_ROOT = path.resolve(__dirname, "..");
const HOME = process.env.KAWSAR_HOME_OVERRIDE
  ? path.resolve(process.env.KAWSAR_HOME_OVERRIDE)
  : os.homedir();
const IS_WIN = process.platform === "win32";

export const TOOL_ALIASES = {
  lookup: "SCRIPTS/ks_lookup.py",
  dispatch: "SCRIPTS/ks_dispatch.py",
  lint: "SCRIPTS/lint_edit_check.py",
  gate: "SCRIPTS/submit_gate.py",
  filemap: "SCRIPTS/filemap.py",
  codemaps: "SCRIPTS/codemaps.py",
  "watch-pr": "SCRIPTS/watch_pr.py",
  install: "SCRIPTS/ks_install.py",
  validate: "SCRIPTS/validate_stack.py",
  "build-registry": "SCRIPTS/build_registry.py",
  "media-verify": "SCRIPTS/media_verify.py",
  "ui-audit": "SCRIPTS/ui_audit.py",
  "stop-hook": "HOOKS/ks-stop-hook.py",
};

export function resolveStackRoot() {
  const candidates = [
    process.env.KAWSAR_STACK_DIR ? path.resolve(process.env.KAWSAR_STACK_DIR) : null,
    path.resolve(process.cwd()),
    path.join(HOME, ".kawsar-stack"),
    PKG_ROOT,
  ].filter(Boolean);

  for (const dir of candidates) {
    if (
      fs.existsSync(path.join(dir, "SCRIPTS", "ks_lookup.py")) &&
      fs.existsSync(path.join(dir, "MANIFESTS", "registry.json"))
    ) {
      return dir;
    }
  }
  return PKG_ROOT;
}

export function findPython() {
  if (process.env.KAWSAR_FORCE_NO_PYTHON === "1") return null;
  const candidates = [];
  if (process.env.KAWSAR_PYTHON) {
    candidates.push([process.env.KAWSAR_PYTHON]);
  }
  if (IS_WIN) {
    candidates.push(["py", "-3"], ["python"], ["python3"]);
  } else {
    candidates.push(["python3"], ["python"]);
  }

  for (const cand of candidates) {
    const [cmd, ...prefix] = cand;
    try {
      const res = spawnSync(
        cmd,
        [...prefix, "-c", "import sys; raise SystemExit(0 if sys.version_info >= (3, 9) else 1)"],
        { stdio: "ignore", timeout: 3000, windowsHide: true }
      );
      if (res.status === 0) return { cmd, prefix };
    } catch {
      // try next candidate
    }
  }
  return null;
}

function nodeFallbackLookup(stackRoot, args) {
  const reg = JSON.parse(fs.readFileSync(path.join(stackRoot, "MANIFESTS", "registry.json"), "utf8"));
  const trig = JSON.parse(fs.readFileSync(path.join(stackRoot, "MANIFESTS", "triggers.json"), "utf8"));
  const query = args.filter((a) => !a.startsWith("-")).join(" ").toLowerCase().trim();
  const byId = new Map((reg.entries || []).map((e) => [e.id, e]));
  const matches = [];
  for (const r of trig.routes || []) {
    const hits = (r.keywords || []).filter((kw) => {
      const esc = kw.toLowerCase().replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      return new RegExp(`(?<![a-z0-9_])${esc}(?![a-z0-9_])`, "i").test(query);
    });
    if (hits.length > 0) matches.push({ route: r, score: hits.length });
  }
  matches.sort((a, b) => b.score - a.score);
  const pick = (ids) => (ids || []).map((id) => byId.get(id)).filter(Boolean);
  const out = {
    mode: "node-fallback",
    stack_root: stackRoot,
    query,
    skills: [],
    packs: [],
    commands: [],
    agents: [],
    rules: [],
  };
  const seen = new Set();
  for (const { route } of matches.slice(0, 4)) {
    for (const bucket of ["skills", "packs", "commands", "agents", "rules"]) {
      for (const e of pick(route[bucket])) {
        if (!seen.has(e.id)) {
          seen.add(e.id);
          out[bucket].push({ id: e.id, path: path.join(stackRoot, e.path) });
        }
      }
    }
  }
  if (args.includes("--json")) {
    console.log(JSON.stringify(out, null, 2));
  } else {
    console.log(`[KS_DEGRADED: no_python] Lookup via Node.js fallback (root: ${stackRoot})`);
    for (const bucket of ["commands", "skills", "packs", "agents", "rules"]) {
      if (out[bucket].length) {
        console.log(`${bucket}:`);
        for (const it of out[bucket]) console.log(`  - ${it.id}: ${it.path}`);
      }
    }
    if (!matches.length) console.log("No keyword matches; load CORE/KS-SYSTEM.md and COMMANDS/ks-mode.md.");
  }
  return 0;
}

function nodeFallbackDispatch(stackRoot, args) {
  const cmds = JSON.parse(fs.readFileSync(path.join(stackRoot, "MANIFESTS", "commands.json"), "utf8")).commands || {};
  if (args.includes("--list") || args.length === 0) {
    console.log("[KS_DEGRADED: no_python] Commands:");
    for (const k of Object.keys(cmds).sort()) {
      console.log(`  /${k.padEnd(16)} ${cmds[k].description || ""}`);
    }
    return 0;
  }
  const name = args[0].replace(/^\//, "");
  const entry = cmds[name];
  if (!entry) {
    console.error(`Unknown command: ${name}`);
    return 2;
  }
  const wantBundle = args.includes("--bundle");
  const noCore = args.includes("--no-core");
  const wantJson = args.includes("--json");
  const files = {
    core: noCore ? [] : (entry.core || []).map((p) => path.join(stackRoot, p)),
    command: entry.command_file ? [path.join(stackRoot, entry.command_file)] : [],
    skills: (entry.skills || []).map((p) => path.join(stackRoot, p)),
    packs: (entry.packs || []).map((p) => path.join(stackRoot, p)),
    agents: (entry.agent ? [entry.agent] : []).map((p) => path.join(stackRoot, p)),
    subagents: (entry.subagents || []).map((p) => path.join(stackRoot, p)),
    rules: (entry.rules || []).map((p) => path.join(stackRoot, p)),
    scripts: (entry.scripts || []).map((p) => path.join(stackRoot, p)),
  };
  if (wantJson) {
    console.log(JSON.stringify({ id: name, command: `/${name}`, mode: "node-fallback", stack_root: stackRoot, files }, null, 2));
    return 0;
  }
  const inlineCats = ["core", "command", "skills", "packs", "rules"];
  if (wantBundle) {
    let chars = 0;
    let count = 0;
    for (const cat of inlineCats) {
      for (const f of files[cat]) {
        if (!fs.existsSync(f)) continue;
        const txt = fs.readFileSync(f, "utf8");
        chars += txt.length;
        count += 1;
        console.log(`\n===== ${cat.toUpperCase()}: ${f} =====\n${txt.trim()}`);
      }
    }
    console.log(`\n<!-- BUNDLE_TOKENS_EST: ${Math.max(1, Math.floor(chars / 4))} | FILES: ${count} | MODE: node-fallback -->`);
    return 0;
  }
  console.log(`[KS_DEGRADED: no_python] /${name} (${entry.description || ""})`);
  for (const [cat, list] of Object.entries(files)) {
    if (list.length) console.log(`  ${cat}: ${list.join(", ")}`);
  }
  return 0;
}

function nodeFallbackGate(args) {
  const secretRe = /(AKIA[0-9A-Z]{16}|sk-(?:proj|ant)?-?[A-Za-z0-9_-]{20,}|github_pat_[A-Za-z0-9_]{20,}|-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----)/;
  const conflictRe = /^(<<<<<<<|=======|>>>>>>>)/m;
  const filesIdx = args.indexOf("--files");
  const files = filesIdx >= 0 ? args.slice(filesIdx + 1).filter((a) => !a.startsWith("-")) : [];
  console.log("[KS_DEGRADED: no_python] Running Node.js basic hygiene scan (secrets + conflict markers).");
  const blockers = [];
  for (const f of files) {
    if (!fs.existsSync(f)) continue;
    const txt = fs.readFileSync(f, "utf8");
    if (secretRe.test(txt)) blockers.push(`Potential secret in ${f}`);
    if (conflictRe.test(txt)) blockers.push(`Merge conflict marker in ${f}`);
  }
  if (blockers.length) {
    for (const b of blockers) console.error(`  - BLOCKER: ${b}`);
    return 1;
  }
  console.log("VERIFICATION_TIER: DEGRADED(no_python) - basic secret/conflict scan passed; run full test suite and 3-persona audit manually.");
  return 0;
}

export function runTool(argv) {
  const [rawTool, ...toolArgs] = argv;
  if (!rawTool || rawTool === "-h" || rawTool === "--help") {
    console.log(`ks-run - Cross-platform Kawsar-Stack tool runner

Usage:
  ks-run <tool> [args...]
  kawsar-stack run <tool> [args...]

Tools:
  lookup          Query skills, packs, commands, agents, rules (--detect-stack, --json)
  dispatch        Resolve or bundle any /ks-* command (--list, --json, --bundle, --tokens, --no-core)
  lint            Diff-filtered syntax and lint checker (--git-diff, --staged, <files...>)
  gate            Anti-fake pre-completion verification gate (--check-cmd, --audit-json, --files)
  filemap         Compact AST/regex file outline for large files
  codemaps        Repository symbol and structure map
  watch-pr        Poll GitHub PR checks and review comments
  media-verify    Verify video/audio/caption outputs via ffprobe/ffmpeg
  ui-audit        Static visual craft, typography, motion, a11y, and CSS bloat auditor
  stop-hook       Portable pre-completion hook checking verified gate receipt
  install         Low-level custom-directory installer and system-prompt exporter
  validate        Validate Kawsar-Stack integrity and manifests
  build-registry  Rebuild MANIFESTS/registry.json, commands.json, and DOCS/INVENTORY.md
`);
    return 0;
  }

  const stackRoot = resolveStackRoot();
  const relScript = TOOL_ALIASES[rawTool] || (rawTool.endsWith(".py") ? (rawTool.includes("/") ? rawTool : `SCRIPTS/${rawTool}`) : null);
  if (!relScript) {
    console.error(`Unknown Kawsar-Stack tool '${rawTool}'. Run 'ks-run --help' for valid tools.`);
    return 2;
  }

  const scriptPath = path.join(stackRoot, relScript);
  if (!fs.existsSync(scriptPath)) {
    console.error(`Script not found: ${scriptPath} (resolved stack root: ${stackRoot})`);
    return 2;
  }

  const py = findPython();
  if (!py) {
    if (rawTool === "lookup" || rawTool === "ks_lookup.py") return nodeFallbackLookup(stackRoot, toolArgs);
    if (rawTool === "dispatch" || rawTool === "ks_dispatch.py") return nodeFallbackDispatch(stackRoot, toolArgs);
    if (rawTool === "gate" || rawTool === "submit_gate.py") return nodeFallbackGate(toolArgs);
    console.error(
      `[KS_DEGRADED: no_python] Python 3.9+ not found for '${rawTool}'. Install Python 3.9+ or set KAWSAR_PYTHON, or run checks natively.`
    );
    return 2;
  }

  const scriptsDir = path.join(stackRoot, "SCRIPTS");
  const env = {
    ...process.env,
    KAWSAR_STACK_DIR: stackRoot,
    PYTHONPATH: process.env.PYTHONPATH ? `${scriptsDir}${path.delimiter}${process.env.PYTHONPATH}` : scriptsDir,
    PYTHONUTF8: "1",
    PYTHONIOENCODING: "utf-8",
    PYTHONDONTWRITEBYTECODE: "1",
    PAGER: "cat",
    GIT_PAGER: "cat",
    GIT_TERMINAL_PROMPT: "0",
  };

  const res = spawnSync(py.cmd, [...py.prefix, "-B", scriptPath, ...toolArgs], {
    stdio: "inherit",
    env,
    windowsHide: true,
  });

  if (res.error) {
    console.error(`Failed to execute ${py.cmd}: ${res.error.message}`);
    return 1;
  }
  return res.status ?? 1;
}

if (process.argv[1] && path.resolve(process.argv[1]) === __filename) {
  process.exit(runTool(process.argv.slice(2)));
}
