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
  "doc-compress": "SCRIPTS/doc_compress_check.py",
  "stop-hook": "HOOKS/ks-stop-hook.py",
};

const IGNORE_DIRS = new Set([
  ".git", "node_modules", ".venv", "venv", "dist", "build", "target",
  "__pycache__", ".next", ".nuxt", ".svelte-kit", ".turbo", ".cache",
  ".tox", "coverage", "vendor", ".gradle", "Pods", "out",
  ".pytest_cache", ".mypy_cache", ".ruff_cache", ".terraform", ".idea", ".vscode",
]);

export function resolveStackRoot() {
  // Check local repo cwd BEFORE KAWSAR_STACK_DIR so local stack dev/hooks never run stale global copies
  const candidates = [
    path.resolve(process.cwd()),
    process.env.KAWSAR_STACK_DIR ? path.resolve(process.env.KAWSAR_STACK_DIR) : null,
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

function isInsideDir(baseDir, candidatePath) {
  const rel = path.relative(path.resolve(baseDir), path.resolve(candidatePath));
  return rel !== "" && !rel.startsWith("..") && !path.isAbsolute(rel);
}

function normalizeQueryText(text) {
  return text
    .toLowerCase()
    .replace(/(?<![a-z0-9])c\+\+(?![a-z0-9])/g, " cpp ")
    .replace(/(?<![a-z0-9])c#(?![a-z0-9])/g, " csharp ")
    .replace(/(?<![a-z0-9])f#(?![a-z0-9])/g, " fsharp ")
    .replace(/(?<![a-z0-9])\.net(?![a-z0-9])/g, " dotnet ")
    .replace(/(?<![a-z0-9])node\.js(?![a-z0-9])/g, " nodejs ")
    .replace(/(?<![a-z0-9])next\.js(?![a-z0-9])/g, " nextjs ");
}

function detectStackNode(stackRoot, repoDir, byId) {
  const smap = JSON.parse(fs.readFileSync(path.join(stackRoot, "MANIFESTS", "stack-mappings.json"), "utf8"));
  const markerFiles = new Set();
  const exts = new Set();

  function walk(dir, depth) {
    if (depth > 3) return;
    let entries;
    try {
      entries = fs.readdirSync(dir, { withFileTypes: true });
    } catch {
      return;
    }
    for (const ent of entries) {
      if (ent.isDirectory()) {
        if (!IGNORE_DIRS.has(ent.name)) walk(path.join(dir, ent.name), depth + 1);
      } else if (ent.isFile()) {
        if (depth <= 2) markerFiles.add(ent.name);
        const ext = path.extname(ent.name).toLowerCase();
        if (ext) exts.add(ext);
      }
    }
  }

  walk(repoDir, 1);

  const stacks = [];
  const recIds = byId.has("common") ? ["common"] : [];
  for (const [stackName, cfg] of Object.entries(smap.stacks || {})) {
    const fileHit = (cfg.files || []).some((f) => markerFiles.has(f));
    const extHit = (cfg.extensions || []).some((e) => exts.has(e.toLowerCase()));
    if (fileHit || extHit) {
      stacks.push(stackName);
      for (const bucket of ["rules", "packs", "agents"]) {
        for (const ref of cfg[bucket] || []) {
          if (!recIds.includes(ref)) recIds.push(ref);
        }
      }
    }
  }
  const recommended = recIds
    .map((id) => byId.get(id))
    .filter(Boolean)
    .map((e) => ({ ...e, resolved_path: path.join(stackRoot, e.path) }));

  return { stacks, recommended };
}

function nodeFallbackLookup(stackRoot, args) {
  const reg = JSON.parse(fs.readFileSync(path.join(stackRoot, "MANIFESTS", "registry.json"), "utf8"));
  const trig = JSON.parse(fs.readFileSync(path.join(stackRoot, "MANIFESTS", "triggers.json"), "utf8"));
  const entries = reg.entries || [];
  const byId = new Map(entries.map((e) => [e.id, e]));

  let wantJson = false;
  let detectDir = null;
  let listKind = null;
  let topK = 8;
  const queryParts = [];

  for (let i = 0; i < args.length; i++) {
    const a = args[i];
    if (a === "--json") wantJson = true;
    else if (a === "--abs" || a === "--rel") continue;
    else if (a === "--detect-stack") {
      if (i + 1 >= args.length || args[i + 1].startsWith("-")) {
        console.error("ERROR: --detect-stack requires a directory argument");
        return 2;
      }
      detectDir = path.resolve(args[++i]);
    } else if (a === "--top") {
      topK = Math.max(1, parseInt(args[++i] || "8", 10) || 8);
    } else if (a === "--list") {
      if (i + 1 < args.length && !args[i + 1].startsWith("-")) listKind = args[++i];
      else listKind = "ALL";
    } else if (!a.startsWith("-")) {
      queryParts.push(a);
    }
  }

  if (listKind !== null) {
    const filtered = listKind === "ALL" ? entries : entries.filter((e) => e.kind === listKind);
    if (listKind !== "ALL" && filtered.length === 0) {
      console.error(`ERROR: Unknown kind '${listKind}'`);
      return 2;
    }
    const resolved = filtered.map((e) => ({ ...e, resolved_path: path.join(stackRoot, e.path) }));
    if (wantJson) {
      console.log(JSON.stringify({ mode: "node-fallback", root: stackRoot, entries: resolved }, null, 2));
    } else {
      console.log(`[KS_DEGRADED: no_python] Listing (${resolved.length} entries):`);
      for (const e of resolved) {
        console.log(`[${e.kind.padEnd(7)}] ${e.id.padEnd(28)} ${e.resolved_path} (${e.tokens_est} tok)`);
      }
    }
    return 0;
  }

  let detected = null;
  if (detectDir) {
    if (!fs.existsSync(detectDir) || !fs.statSync(detectDir).isDirectory()) {
      console.error(`ERROR: Not a directory: ${detectDir}`);
      return 2;
    }
    detected = detectStackNode(stackRoot, detectDir, byId);
  }

  const rawQuery = queryParts.join(" ").trim();
  const normQuery = normalizeQueryText(rawQuery);
  const qToks = new Set((normQuery.match(/[a-z0-9]+/g) || []));
  let results = [];

  if (rawQuery) {
    const scores = new Map();
    for (const r of trig.routes || []) {
      let hits = 0;
      for (const rawKw of r.keywords || []) {
        const kw = normalizeQueryText(rawKw).trim();
        const esc = kw.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
        if (new RegExp(`(?<![a-z0-9])${esc}(?![a-z0-9])`, "i").test(normQuery)) {
          hits += kw.includes(" ") ? 4 : 3;
        }
      }
      if (hits > 0) {
        for (const bucket of ["core", "skills", "commands", "agents", "packs", "rules", "scripts"]) {
          for (const id of r[bucket] || []) {
            scores.set(id, (scores.get(id) || 0) + hits);
          }
        }
      }
    }
    for (const e of entries) {
      const idToks = new Set((normalizeQueryText(`${e.id} ${(e.tags || []).join(" ")}`).match(/[a-z0-9]+/g) || []));
      let strong = 0;
      for (const t of qToks) if (idToks.has(t)) strong += 1;
      if (strong > 0) scores.set(e.id, (scores.get(e.id) || 0) + strong * 2);
    }
    results = [...scores.entries()]
      .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
      .slice(0, topK)
      .map(([id, score]) => {
        const e = byId.get(id);
        return e ? { ...e, score, resolved_path: path.join(stackRoot, e.path) } : null;
      })
      .filter(Boolean);
  }

  if (wantJson) {
    const payload = { mode: "node-fallback", root: stackRoot };
    if (detected) {
      payload.repo = detectDir;
      payload.stacks = detected.stacks;
      payload.recommended = detected.recommended;
    }
    if (rawQuery) {
      payload.query = rawQuery;
      payload.results = results;
    }
    console.log(JSON.stringify(payload, null, 2));
    return 0;
  }

  console.log(`[KS_DEGRADED: no_python] Lookup via Node.js fallback (root: ${stackRoot})`);
  if (detected) {
    console.log(`Detected stacks in ${detectDir}: ${detected.stacks.length ? detected.stacks.join(", ") : "none"}`);
    for (const e of detected.recommended) {
      console.log(`  [${e.kind.padEnd(7)}] ${e.id.padEnd(28)} -> ${e.resolved_path} (${e.tokens_est} tok)`);
    }
  }
  if (rawQuery) {
    if (results.length) {
      console.log(`Results for '${rawQuery}':`);
      for (const e of results) {
        console.log(`  [${e.kind.padEnd(7)}] ${e.id.padEnd(28)} -> ${e.resolved_path} (${e.tokens_est} tok)`);
      }
    } else {
      console.log("No keyword matches; load CORE/KS-SYSTEM.md and COMMANDS/ks-mode.md.");
    }
  }
  return 0;
}

function nodeFallbackDispatch(stackRoot, args) {
  const cmds = JSON.parse(fs.readFileSync(path.join(stackRoot, "MANIFESTS", "commands.json"), "utf8")).commands || {};
  let wantList = false;
  let wantBundle = false;
  let wantTokens = false;
  let noCore = false;
  let wantJson = false;
  let rawName = null;

  for (let i = 0; i < args.length; i++) {
    const a = args[i];
    if (a === "--list") wantList = true;
    else if (a === "--bundle") wantBundle = true;
    else if (a === "--tokens") wantTokens = true;
    else if (a === "--no-core") noCore = true;
    else if (a === "--json") wantJson = true;
    else if (a === "--repo" || a === "--stack-inject") i += 1;
    else if (!a.startsWith("-") && rawName === null) rawName = a;
  }

  if (wantList || !rawName) {
    console.log("[KS_DEGRADED: no_python] Commands:");
    for (const k of Object.keys(cmds).sort()) {
      console.log(`  /${k.padEnd(16)} ${cmds[k].description || ""}`);
    }
    return 0;
  }

  const name = rawName.replace(/^\//, "");
  const entry = cmds[name];
  if (!entry) {
    console.error(`Unknown command: ${name}`);
    return 2;
  }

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

  const inlineCats = ["core", "command", "skills", "packs", "agents", "rules"];
  if (wantTokens) {
    let total = 0;
    for (const cat of inlineCats) {
      for (const f of files[cat]) {
        if (!fs.existsSync(f)) continue;
        total += Math.max(1, Math.floor(fs.readFileSync(f, "utf8").length / 4));
      }
    }
    console.log(`/${name}: ~${total} tokens (node-fallback)`);
    return 0;
  }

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
  const secretRe =
    /(AKIA[0-9A-Z]{16}|sk-(?:proj-|ant-)?(?=[A-Za-z0-9_-]*[0-9])[A-Za-z0-9_-]{20,}|github_pat_[A-Za-z0-9_]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----)/;
  const conflictRe = /^(<<<<<<<\s|=======\s*$|>>>>>>>\s)/m;
  const tautologyRe =
    /(?:^\s*assert\s+True\b|^\s*assert\s+1\s*==\s*1\b|expect\s*\(\s*true\s*\)\s*\.toBe\s*\(\s*true\s*\)|assert\.ok\s*\(\s*true\s*\))/m;
  const stubRe =
    /(?:\/\/|#)\s*\.\.\.\s*(?:existing\s+code|rest\s+of\s+(?:the\s+)?file|remaining\s+code)\s*\.\.\.|\btodo!\s*\(\)|\bunimplemented!\s*\(\)|\braise\s+NotImplementedError\b/i;
  const testPathRe = /(^|\/|_|\.)tests?($|\/|_|\.)|\.spec\./i;

  let repoDir = process.cwd();
  let warnOnly = false;
  const explicitFiles = [];

  for (let i = 0; i < args.length; i++) {
    const a = args[i];
    if (a === "--repo" && i + 1 < args.length) {
      repoDir = path.resolve(args[++i]);
    } else if (a === "--warn-only") {
      warnOnly = true;
    } else if (a === "--files") {
      while (i + 1 < args.length && !args[i + 1].startsWith("-")) {
        explicitFiles.push(path.resolve(repoDir, args[++i]));
      }
    }
  }

  let files = explicitFiles;
  if (files.length === 0) {
    const st = spawnSync("git", ["-C", repoDir, "status", "--porcelain=v1", "-z", "-uall"], {
      encoding: "utf8",
      windowsHide: true,
    });
    if (st.status === 0 && st.stdout) {
      const parts = st.stdout.split("\0");
      for (let i = 0; i < parts.length; i++) {
        const entry = parts[i];
        if (entry.length < 4) continue;
        const x = entry[0];
        let rel = entry.slice(3);
        if (x === "R" || x === "C") i += 1;
        files.push(path.resolve(repoDir, rel));
      }
    }
  }

  console.log(`[KS_DEGRADED: no_python] Running Node.js hygiene scan on ${files.length} file(s).`);
  const blockers = [];
  for (const f of files) {
    let st;
    try {
      st = fs.statSync(f);
    } catch {
      continue;
    }
    if (!st.isFile() || st.size > 2_000_000) continue;
    const txt = fs.readFileSync(f, "utf8");
    const rel = path.relative(repoDir, f).replace(/\\/g, "/");
    if (secretRe.test(txt)) blockers.push(`Potential secret in ${rel}`);
    if (conflictRe.test(txt)) blockers.push(`Merge conflict marker in ${rel}`);
    if (stubRe.test(txt)) blockers.push(`Lazy truncation stub / unimplemented placeholder in ${rel}`);
    if (testPathRe.test(rel) && tautologyRe.test(txt)) {
      blockers.push(`Tautological fake test assertion in ${rel}`);
    }
  }

  if (blockers.length) {
    for (const b of blockers) console.error(`  - BLOCKER: ${b}`);
    return warnOnly ? 0 : 1;
  }
  console.log(
    "VERIFICATION_TIER: DEGRADED(no_python) - basic hygiene scan passed; run full test suite and 3-persona audit manually."
  );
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
  gate            Anti-fake pre-completion verification gate (--double-confirm, --check-cmd, --audit)
  filemap         Compact AST/regex file outline for large files
  codemaps        Repository symbol and structure map
  watch-pr        Poll GitHub PR checks and review comments
  media-verify    Verify video/audio/caption outputs via ffprobe/ffmpeg
  ui-audit        Static visual craft, typography, motion, a11y, and responsive auditor
  doc-compress    Deterministic structural validator for compressed markdown docs
  stop-hook       Portable pre-completion hook checking verified gate receipt
  install         Low-level custom-directory installer and system-prompt exporter
  validate        Validate Kawsar-Stack integrity and manifests
  build-registry  Rebuild MANIFESTS/registry.json, commands.json, and DOCS/INVENTORY.md
`);
    return 0;
  }

  const stackRoot = resolveStackRoot();
  let relScript = null;
  if (Object.prototype.hasOwnProperty.call(TOOL_ALIASES, rawTool)) {
    relScript = TOOL_ALIASES[rawTool];
  } else if (rawTool.endsWith(".py")) {
    if (
      path.isAbsolute(rawTool) ||
      rawTool.includes("..") ||
      rawTool.includes("\\") ||
      rawTool.startsWith("/")
    ) {
      console.error(`Refused unsafe script path '${rawTool}'.`);
      return 2;
    }
    relScript = rawTool.includes("/") ? rawTool : `SCRIPTS/${rawTool}`;
  }

  if (!relScript) {
    console.error(`Unknown Kawsar-Stack tool '${rawTool}'. Run 'ks-run --help' for valid tools.`);
    return 2;
  }

  const scriptPath = path.resolve(stackRoot, relScript);
  const allowedScripts = path.resolve(stackRoot, "SCRIPTS");
  const allowedHooks = path.resolve(stackRoot, "HOOKS");
  if (!isInsideDir(allowedScripts, scriptPath) && !isInsideDir(allowedHooks, scriptPath)) {
    console.error(`Refused script path outside SCRIPTS/ or HOOKS/: '${rawTool}'.`);
    return 2;
  }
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

function isDirectExecution() {
  if (!process.argv[1]) return false;
  try {
    return fs.realpathSync(process.argv[1]) === fs.realpathSync(__filename);
  } catch {
    return path.resolve(process.argv[1]) === __filename;
  }
}

if (isDirectExecution()) {
  process.exitCode = runTool(process.argv.slice(2));
}
