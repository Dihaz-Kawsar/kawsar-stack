#!/usr/bin/env node
/**
 * Kawsar-Stack global CLI installer and updater (Windows, macOS, Linux).
 * Zero dependencies. Detects 24 AI harnesses, supports SymLink (global single source)
 * and Harness-Specific Copy modes, and handles fresh installs and updates.
 */

import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import readline from "node:readline";
import { fileURLToPath } from "node:url";
import { runTool } from "./ks-run.mjs";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const PKG_ROOT = path.resolve(__dirname, "..");
const PKG_JSON = JSON.parse(fs.readFileSync(path.join(PKG_ROOT, "package.json"), "utf8"));
const VERSION = PKG_JSON.version || "0.1.0";

const HOME = process.env.KAWSAR_HOME_OVERRIDE
  ? path.resolve(process.env.KAWSAR_HOME_OVERRIDE)
  : os.homedir();
const IS_WIN = process.platform === "win32";
const GLOBAL_DIR = path.join(HOME, ".kawsar-stack");
const STATE_FILE = path.join(GLOBAL_DIR, ".ks-install-state.json");

const STACK_COPY_ENTRIES = [
  "AGENTS.md",
  "README.md",
  "INSTALL.md",
  "LICENSE",
  "CHANGELOG.md",
  "CORE",
  "SKILLS",
  "PACKS",
  "AGENTS",
  "COMMANDS",
  "RULES",
  "MANIFESTS",
  "SCRIPTS",
  "HOOKS",
  "DOCS",
];

const USE_COLOR = Boolean(process.stdout.isTTY && !process.env.NO_COLOR);
const c = {
  bold: (s) => (USE_COLOR ? `\x1b[1m${s}\x1b[0m` : s),
  dim: (s) => (USE_COLOR ? `\x1b[2m${s}\x1b[0m` : s),
  cyan: (s) => (USE_COLOR ? `\x1b[36m${s}\x1b[0m` : s),
  green: (s) => (USE_COLOR ? `\x1b[32m${s}\x1b[0m` : s),
  yellow: (s) => (USE_COLOR ? `\x1b[33m${s}\x1b[0m` : s),
  red: (s) => (USE_COLOR ? `\x1b[31m${s}\x1b[0m` : s),
};

function xdgConfig(...parts) {
  const base =
    IS_WIN && process.env.APPDATA
      ? process.env.APPDATA
      : process.env.XDG_CONFIG_HOME || path.join(HOME, ".config");
  return path.join(base, ...parts);
}

const HARNESSES = [
  {
    id: "claude-code",
    name: "Claude Code",
    detectDirs: [path.join(HOME, ".claude")],
    detectBins: ["claude"],
    targets: {
      skills: path.join(HOME, ".claude", "skills"),
      commands: path.join(HOME, ".claude", "commands"),
      agents: path.join(HOME, ".claude", "agents"),
      rules: path.join(HOME, ".claude", "rules"),
    },
  },
  {
    id: "cursor",
    name: "Cursor",
    detectDirs: [path.join(HOME, ".cursor")],
    detectBins: ["cursor"],
    targets: {
      skills: path.join(HOME, ".cursor", "skills"),
      commands: path.join(HOME, ".cursor", "commands"),
      agents: path.join(HOME, ".cursor", "agents"),
      rules: path.join(HOME, ".cursor", "rules"),
    },
  },
  {
    id: "antigravity",
    name: "Antigravity",
    detectDirs: [path.join(HOME, ".gemini", "antigravity")],
    detectBins: ["agy", "antigravity"],
    targets: {
      skills: path.join(HOME, ".gemini", "antigravity", "skills"),
      commands: path.join(HOME, ".gemini", "antigravity", "global_workflows"),
      agents: path.join(HOME, ".gemini", "antigravity", "agents"),
      rules: path.join(HOME, ".gemini", "antigravity", "rules"),
    },
  },
  {
    id: "codex",
    name: "OpenAI Codex CLI",
    detectDirs: [path.join(HOME, ".codex")],
    detectBins: ["codex"],
    targets: {
      skills: path.join(HOME, ".codex", "skills"),
      commands: path.join(HOME, ".codex", "prompts"),
      agents: path.join(HOME, ".codex", "agents"),
    },
  },
  {
    id: "windsurf",
    name: "Windsurf",
    detectDirs: [path.join(HOME, ".codeium", "windsurf")],
    detectBins: ["windsurf"],
    targets: {
      skills: path.join(HOME, ".codeium", "windsurf", "skills"),
      commands: path.join(HOME, ".codeium", "windsurf", "global_workflows"),
      rules: path.join(HOME, ".codeium", "windsurf", "memories"),
    },
  },
  {
    id: "opencode",
    name: "OpenCode",
    detectDirs: [xdgConfig("opencode")],
    detectBins: ["opencode"],
    targets: {
      skills: path.join(xdgConfig("opencode"), "skills"),
      commands: path.join(xdgConfig("opencode"), "commands"),
      agents: path.join(xdgConfig("opencode"), "agents"),
    },
  },
  {
    id: "cline",
    name: "Cline",
    detectDirs: [path.join(HOME, ".cline")],
    detectBins: ["cline"],
    targets: {
      skills: path.join(HOME, ".cline", "skills"),
      commands: path.join(HOME, ".cline", "workflows"),
      rules: path.join(HOME, ".cline", "rules"),
    },
  },
  {
    id: "roo-code",
    name: "Roo Code",
    detectDirs: [path.join(HOME, ".roo")],
    detectBins: ["roo"],
    targets: {
      skills: path.join(HOME, ".roo", "skills"),
      commands: path.join(HOME, ".roo", "commands"),
      rules: path.join(HOME, ".roo", "rules"),
    },
  },
  {
    id: "gemini-cli",
    name: "Gemini CLI",
    detectDirs: [path.join(HOME, ".gemini")],
    detectBins: ["gemini"],
    targets: {
      skills: path.join(HOME, ".gemini", "skills"),
      commands: path.join(HOME, ".gemini", "commands"),
    },
  },
  {
    id: "github-copilot",
    name: "GitHub Copilot",
    detectDirs: [path.join(HOME, ".copilot")],
    detectBins: ["copilot"],
    targets: {
      skills: path.join(HOME, ".copilot", "skills"),
      agents: path.join(HOME, ".copilot", "agents"),
    },
  },
  {
    id: "aider",
    name: "Aider",
    detectDirs: [path.join(HOME, ".aider")],
    detectBins: ["aider"],
    targets: {
      skills: path.join(HOME, ".aider", "skills"),
      rules: path.join(HOME, ".aider", "rules"),
    },
  },
  {
    id: "continue",
    name: "Continue",
    detectDirs: [path.join(HOME, ".continue")],
    detectBins: ["cn"],
    targets: {
      skills: path.join(HOME, ".continue", "skills"),
      commands: path.join(HOME, ".continue", "prompts"),
      rules: path.join(HOME, ".continue", "rules"),
    },
  },
  {
    id: "goose",
    name: "Goose",
    detectDirs: [xdgConfig("goose")],
    detectBins: ["goose"],
    targets: {
      skills: path.join(xdgConfig("goose"), "skills"),
      commands: path.join(xdgConfig("goose"), "recipes"),
    },
  },
  {
    id: "amp",
    name: "Amp",
    detectDirs: [xdgConfig("amp"), path.join(HOME, ".amp")],
    detectBins: ["amp"],
    targets: {
      skills: path.join(xdgConfig("amp"), "skills"),
      commands: path.join(xdgConfig("amp"), "commands"),
    },
  },
  {
    id: "kilo-code",
    name: "Kilo Code",
    detectDirs: [path.join(HOME, ".kilocode")],
    detectBins: ["kilocode"],
    targets: {
      skills: path.join(HOME, ".kilocode", "skills"),
      commands: path.join(HOME, ".kilocode", "workflows"),
      rules: path.join(HOME, ".kilocode", "rules"),
    },
  },
  {
    id: "trae",
    name: "Trae",
    detectDirs: [path.join(HOME, ".trae")],
    detectBins: ["trae"],
    targets: {
      skills: path.join(HOME, ".trae", "skills"),
      rules: path.join(HOME, ".trae", "rules"),
    },
  },
  {
    id: "zed",
    name: "Zed AI",
    detectDirs: [xdgConfig("zed")],
    detectBins: ["zed"],
    targets: {
      skills: path.join(xdgConfig("zed"), "skills"),
      commands: path.join(xdgConfig("zed"), "prompts"),
    },
  },
  {
    id: "augment",
    name: "Augment Code",
    detectDirs: [path.join(HOME, ".augment")],
    detectBins: ["auggie"],
    targets: {
      skills: path.join(HOME, ".augment", "skills"),
      rules: path.join(HOME, ".augment", "rules"),
    },
  },
  {
    id: "qwen-code",
    name: "Qwen Code",
    detectDirs: [path.join(HOME, ".qwen")],
    detectBins: ["qwen"],
    targets: {
      skills: path.join(HOME, ".qwen", "skills"),
      commands: path.join(HOME, ".qwen", "commands"),
      agents: path.join(HOME, ".qwen", "agents"),
    },
  },
  {
    id: "factory-droid",
    name: "Factory Droid",
    detectDirs: [path.join(HOME, ".factory")],
    detectBins: ["droid"],
    targets: {
      skills: path.join(HOME, ".factory", "skills"),
      commands: path.join(HOME, ".factory", "commands"),
      agents: path.join(HOME, ".factory", "droids"),
    },
  },
  {
    id: "junie",
    name: "JetBrains Junie",
    detectDirs: [path.join(HOME, ".junie")],
    detectBins: [],
    targets: {
      skills: path.join(HOME, ".junie", "skills"),
      rules: path.join(HOME, ".junie", "guidelines"),
    },
  },
  {
    id: "kiro",
    name: "Kiro",
    detectDirs: [path.join(HOME, ".kiro")],
    detectBins: ["kiro"],
    targets: {
      skills: path.join(HOME, ".kiro", "skills"),
      rules: path.join(HOME, ".kiro", "steering"),
    },
  },
  {
    id: "pi-agent",
    name: "Pi Coding Agent",
    detectDirs: [path.join(HOME, ".pi", "agent")],
    detectBins: ["pi"],
    targets: {
      skills: path.join(HOME, ".pi", "agent", "skills"),
      commands: path.join(HOME, ".pi", "agent", "prompts"),
    },
  },
  {
    id: "universal-agents",
    name: "Universal (.agents)",
    detectDirs: [path.join(HOME, ".agents")],
    detectBins: [],
    targets: {
      skills: path.join(HOME, ".agents", "skills"),
      commands: path.join(HOME, ".agents", "commands"),
      agents: path.join(HOME, ".agents", "agents"),
    },
  },
];

const PATH_DIRS = (process.env.PATH || "")
  .split(path.delimiter)
  .map((d) => d.trim().replace(/^"+|"+$/g, ""))
  .filter(Boolean);
const WIN_EXTS = IS_WIN ? (process.env.PATHEXT || ".EXE;.CMD;.BAT;.COM").split(";") : [""];

function binExists(binName) {
  for (const dir of PATH_DIRS) {
    for (const ext of WIN_EXTS) {
      const candidate = path.join(dir, binName + ext);
      try {
        if (fs.statSync(candidate).isFile()) return true;
      } catch {
        // continue
      }
    }
  }
  return false;
}

function detectHarness(h) {
  return h.detectDirs.some((d) => fs.existsSync(d)) || (h.detectBins || []).some((b) => binExists(b));
}

function pathExistsOrSymlink(target) {
  try {
    fs.lstatSync(target);
    return true;
  } catch {
    return false;
  }
}

function rmSafe(target) {
  try {
    fs.rmSync(target, { recursive: true, force: true });
  } catch {
    try {
      fs.unlinkSync(target);
    } catch {
      // ignore missing path
    }
  }
}

function copyRecursive(src, dst) {
  const st = fs.statSync(src);
  if (st.isDirectory()) {
    fs.mkdirSync(dst, { recursive: true });
    for (const entry of fs.readdirSync(src, { withFileTypes: true })) {
      if (entry.name === ".git" || entry.name === "__pycache__" || entry.name === "node_modules") continue;
      copyRecursive(path.join(src, entry.name), path.join(dst, entry.name));
    }
  } else {
    fs.mkdirSync(path.dirname(dst), { recursive: true });
    fs.copyFileSync(src, dst);
  }
}

function linkOrCopyItem(src, dst, mode) {
  fs.mkdirSync(path.dirname(dst), { recursive: true });
  rmSafe(dst);
  const isDir = fs.statSync(src).isDirectory();
  if (mode === "symlink") {
    try {
      fs.symlinkSync(src, dst, isDir ? (IS_WIN ? "junction" : "dir") : "file");
      return "symlink";
    } catch {
      copyRecursive(src, dst);
      return "copy-fallback";
    }
  }
  copyRecursive(src, dst);
  return "copy";
}

function loadState() {
  try {
    return JSON.parse(fs.readFileSync(STATE_FILE, "utf8"));
  } catch {
    return null;
  }
}

function saveState(state) {
  fs.mkdirSync(GLOBAL_DIR, { recursive: true });
  fs.writeFileSync(STATE_FILE, JSON.stringify(state, null, 2) + "\n", "utf8");
}

function syncGlobalStore() {
  fs.mkdirSync(GLOBAL_DIR, { recursive: true });
  for (const name of STACK_COPY_ENTRIES) {
    const src = path.join(PKG_ROOT, name);
    if (!fs.existsSync(src)) continue;
    const dst = path.join(GLOBAL_DIR, name);
    rmSafe(dst);
    copyRecursive(src, dst);
  }
  const posixGlobal = GLOBAL_DIR.replace(/\\/g, "/");
  fs.writeFileSync(path.join(GLOBAL_DIR, "env.sh"), `export KAWSAR_STACK_DIR="${posixGlobal}"\n`, "utf8");
  fs.writeFileSync(path.join(GLOBAL_DIR, "env.ps1"), `$env:KAWSAR_STACK_DIR = "${GLOBAL_DIR}"\n`, "utf8");
}

function cleanOldPaths(oldPaths) {
  let removed = 0;
  for (const p of oldPaths || []) {
    if (pathExistsOrSymlink(p)) {
      rmSafe(p);
      removed += 1;
    }
  }
  return removed;
}

function installToHarness(harness, sourceRoot, mode, includePacks, prevPaths = []) {
  // Remove stale entries from previous install of this harness (e.g. if --no-packs toggled)
  cleanOldPaths(prevPaths);

  const installedPaths = [];
  let fallbackCopies = 0;

  const track = (src, dst) => {
    const res = linkOrCopyItem(src, dst, mode);
    if (res === "copy-fallback") fallbackCopies += 1;
    installedPaths.push(dst);
  };

  if (harness.targets.skills) {
    const skillsSrc = path.join(sourceRoot, "SKILLS");
    for (const d of fs.readdirSync(skillsSrc, { withFileTypes: true })) {
      if (d.isDirectory() && d.name.startsWith("ks-")) {
        track(path.join(skillsSrc, d.name), path.join(harness.targets.skills, d.name));
      }
    }
    if (includePacks) {
      const packsSrc = path.join(sourceRoot, "PACKS");
      for (const d of fs.readdirSync(packsSrc, { withFileTypes: true })) {
        if (d.isDirectory() && fs.existsSync(path.join(packsSrc, d.name, "SKILL.md"))) {
          track(path.join(packsSrc, d.name), path.join(harness.targets.skills, `ks-pack-${d.name}`));
        }
      }
    }
  }

  if (harness.targets.commands) {
    const cmdsSrc = path.join(sourceRoot, "COMMANDS");
    for (const f of fs.readdirSync(cmdsSrc)) {
      if (f.startsWith("ks-") && f.endsWith(".md")) {
        track(path.join(cmdsSrc, f), path.join(harness.targets.commands, f));
      }
    }
  }

  if (harness.targets.agents) {
    const agentsSrc = path.join(sourceRoot, "AGENTS");
    for (const f of fs.readdirSync(agentsSrc)) {
      if (f.endsWith(".md")) {
        track(path.join(agentsSrc, f), path.join(harness.targets.agents, f));
      }
    }
    const stackRevSrc = path.join(agentsSrc, "stack-reviewers");
    if (fs.existsSync(stackRevSrc)) {
      for (const f of fs.readdirSync(stackRevSrc)) {
        if (f.endsWith(".md")) {
          track(path.join(stackRevSrc, f), path.join(harness.targets.agents, f));
        }
      }
    }
  }

  if (harness.targets.rules) {
    track(path.join(sourceRoot, "CORE", "KS-SYSTEM.md"), path.join(harness.targets.rules, "ks-system.md"));
    track(path.join(sourceRoot, "CORE", "KS-MODES.md"), path.join(harness.targets.rules, "ks-modes.md"));
    track(path.join(sourceRoot, "RULES", "common.md"), path.join(harness.targets.rules, "ks-common.md"));
  } else if (harness.targets.skills) {
    // Ensure harnesses without a dedicated rules dir still receive CORE/KS-SYSTEM.md
    track(path.join(sourceRoot, "CORE", "KS-SYSTEM.md"), path.join(harness.targets.skills, "ks-system", "SKILL.md"));
  }

  return { installedPaths, fallbackCopies };
}

function uninstallAll(state) {
  let removed = 0;
  if (state && state.installedByHarness) {
    for (const entry of Object.values(state.installedByHarness)) {
      const paths = Array.isArray(entry) ? entry : entry.paths || [];
      removed += cleanOldPaths(paths);
    }
  }
  rmSafe(GLOBAL_DIR);
  console.log(c.green(`Uninstalled Kawsar-Stack (${removed} harness entries + ${GLOBAL_DIR}).`));
}

let _sharedRl = null;
const _lineQueue = [];
const _lineWaiters = [];
let _stdinClosed = false;

function ensureNonTtyReader() {
  if (_sharedRl) return;
  _sharedRl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
  _sharedRl.on("line", (line) => {
    if (_lineWaiters.length > 0) {
      _lineWaiters.shift()(line.trim());
    } else {
      _lineQueue.push(line.trim());
    }
  });
  _sharedRl.on("close", () => {
    _stdinClosed = true;
    while (_lineWaiters.length > 0) {
      _lineWaiters.shift()("");
    }
  });
}

function askLine(question) {
  if (!process.stdin.isTTY) {
    process.stdout.write(question);
    ensureNonTtyReader();
    if (_lineQueue.length > 0) {
      const next = _lineQueue.shift();
      process.stdout.write(next + "\n");
      return Promise.resolve(next);
    }
    if (_stdinClosed) {
      process.stdout.write("\n");
      return Promise.resolve("");
    }
    return new Promise((resolve) => {
      _lineWaiters.push((ans) => {
        resolve(ans);
      });
    });
  }
  const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
  return new Promise((resolve) => {
    let settled = false;
    rl.on("close", () => {
      if (!settled) {
        settled = true;
        resolve("");
      }
    });
    rl.question(question, (ans) => {
      if (!settled) {
        settled = true;
        rl.close();
        resolve(ans.trim());
      }
    });
  });
}

async function interactiveMultiSelect(items, prevState) {
  const prevIds = prevState?.harnesses || [];
  const selected = new Set(
    items.filter((it) => it.detected || prevIds.includes(it.id)).map((it) => it.id)
  );
  if (selected.size === 0) selected.add("universal-agents");

  if (!process.stdin.isTTY || !process.stdin.setRawMode) {
    console.log("\n" + c.bold("Available AI Harnesses (24):"));
    items.forEach((it, idx) => {
      const mark = selected.has(it.id) ? c.green("[x]") : "[ ]";
      const badge = it.detected ? c.green(" [detected]") : c.dim(" [not found]");
      console.log(`  ${String(idx + 1).padStart(2)}. ${mark} ${it.name.padEnd(20)}${badge}`);
    });
    const ans = await askLine(
      "\nEnter numbers to toggle (e.g. 1,4), 'all', 'detected', or press Enter to accept: "
    );
    if (ans.toLowerCase() === "all") {
      items.forEach((it) => selected.add(it.id));
    } else if (ans.toLowerCase() === "detected") {
      selected.clear();
      items.filter((it) => it.detected).forEach((it) => selected.add(it.id));
    } else if (ans) {
      for (const tok of ans.split(/[\s,]+/)) {
        const n = Number(tok);
        if (n >= 1 && n <= items.length) {
          const id = items[n - 1].id;
          if (selected.has(id)) selected.delete(id);
          else selected.add(id);
        }
      }
    }
    return items.filter((it) => selected.has(it.id));
  }

  return new Promise((resolve) => {
    let cursor = 0;
    const render = (first = false) => {
      const totalLines = items.length + 4;
      const rows = process.stdout.rows || 40;
      if (!first) {
        if (rows > totalLines) process.stdout.write(`\x1b[${totalLines}A\x1b[J`);
        else process.stdout.write("\x1b[2J\x1b[H");
      }
      console.log(c.bold("Select AI Harnesses to Install Kawsar-Stack Into:"));
      console.log(c.dim("  Up/Down move | Space toggle | d detected | a all | n none | Enter confirm | q quit\n"));
      items.forEach((it, idx) => {
        const pointer = idx === cursor ? c.cyan(">") : " ";
        const box = selected.has(it.id) ? c.green("[x]") : c.dim("[ ]");
        const det = it.detected ? c.green(" [detected]") : c.dim(" [not installed]");
        const prevEntry = prevState?.installedByHarness?.[it.id];
        const prevMode = prevEntry && !Array.isArray(prevEntry) ? prevEntry.mode : prevState?.mode;
        const prev = prevIds.includes(it.id) && prevMode ? c.yellow(` (${prevMode})`) : "";
        const label = idx === cursor ? c.bold(it.name) : it.name;
        console.log(`  ${pointer} ${box} ${label.padEnd(22)}${det}${prev}`);
      });
      console.log(c.dim(`\n  Selected: ${selected.size} of ${items.length}`));
    };

    readline.emitKeypressEvents(process.stdin);
    process.stdin.setRawMode(true);
    process.stdin.resume();
    render(true);

    const cleanup = () => {
      process.stdin.removeListener("keypress", onKey);
      process.stdin.setRawMode(false);
      process.stdin.pause();
    };

    const onKey = (_str, key) => {
      if (!key) return;
      if ((key.ctrl && key.name === "c") || key.name === "q") {
        cleanup();
        console.log("\nCancelled.");
        process.exit(0);
      } else if (key.name === "up" || key.name === "k") {
        cursor = (cursor - 1 + items.length) % items.length;
        render();
      } else if (key.name === "down" || key.name === "j") {
        cursor = (cursor + 1) % items.length;
        render();
      } else if (key.name === "space") {
        const id = items[cursor].id;
        if (selected.has(id)) selected.delete(id);
        else selected.add(id);
        render();
      } else if (key.name === "a") {
        items.forEach((it) => selected.add(it.id));
        render();
      } else if (key.name === "d") {
        selected.clear();
        items.filter((it) => it.detected).forEach((it) => selected.add(it.id));
        render();
      } else if (key.name === "n") {
        selected.clear();
        render();
      } else if (key.name === "return") {
        cleanup();
        resolve(items.filter((it) => selected.has(it.id)));
      }
    };

    process.stdin.on("keypress", onKey);
  });
}

async function interactiveChoice(title, options) {
  console.log("\n" + c.bold(title));
  options.forEach((opt, i) => {
    console.log(`  ${c.cyan(String(i + 1))}. ${c.bold(opt.label)} - ${c.dim(opt.desc)}`);
  });
  while (true) {
    const ans = await askLine(`Choose [1-${options.length}] (default 1): `);
    if (!ans) return options[0].value;
    const idx = Number(ans) - 1;
    if (idx >= 0 && idx < options.length) return options[idx].value;
    console.log(c.yellow(`Please enter a number between 1 and ${options.length}.`));
  }
}

function parseArgs(argv) {
  const opts = {
    yes: false,
    all: false,
    update: false,
    status: false,
    uninstall: false,
    help: false,
    version: false,
    includePacks: true,
    mode: null,
    harnesses: null,
  };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "-y" || a === "--yes") opts.yes = true;
    else if (a === "--all") opts.all = true;
    else if (a === "--update" || a === "update") opts.update = true;
    else if (a === "--status" || a === "status") opts.status = true;
    else if (a === "--uninstall" || a === "uninstall") opts.uninstall = true;
    else if (a === "-h" || a === "--help") opts.help = true;
    else if (a === "-v" || a === "--version") opts.version = true;
    else if (a === "--no-packs") opts.includePacks = false;
    else if (a === "--mode" && argv[i + 1]) opts.mode = argv[++i].toLowerCase();
    else if (a === "--harnesses" && argv[i + 1]) {
      opts.harnesses = argv[++i].split(",").map((s) => s.trim()).filter(Boolean);
    }
  }
  return opts;
}

function printHelp() {
  console.log(`
Kawsar-Stack CLI v${VERSION} (Windows / macOS / Linux)

Usage:
  kawsar-stack                       Interactive install or update wizard (24 harnesses)
  kawsar-stack --update              Update global store and all previously installed harnesses
  kawsar-stack --status              Show installation state and detected harnesses
  kawsar-stack --uninstall           Remove all Kawsar-Stack symlinks, copies, and ~/.kawsar-stack

Options:
  -y, --yes                          Accept detected harnesses + SymLink mode + all packs
  --all                              Select all 24 supported harnesses
  --harnesses <id1,id2,...>          Comma-separated harness IDs (e.g. claude-code,cursor,codex)
  --mode <symlink|copy>              1. symlink (global store) or 2. copy (harness-specific)
  --no-packs                         Install 20 core skills only (skip 14 domain packs)
  -v, --version                      Print version
  -h, --help                         Show this help
`);
}

function runQuickUpdate(prevState, detectedItems) {
  syncGlobalStore();
  const nextInstalled = {};
  for (const hid of prevState.harnesses || []) {
    const h = detectedItems.find((x) => x.id === hid);
    if (!h) continue;
    const prevEntry = prevState.installedByHarness?.[hid];
    const hMode = prevEntry && !Array.isArray(prevEntry) ? prevEntry.mode : prevState.mode || "symlink";
    const hPacks = prevEntry && !Array.isArray(prevEntry) ? prevEntry.includePacks : prevState.includePacks ?? true;
    const prevPaths = Array.isArray(prevEntry) ? prevEntry : prevEntry?.paths || [];
    const sourceRoot = hMode === "symlink" ? GLOBAL_DIR : PKG_ROOT;
    const { installedPaths } = installToHarness(h, sourceRoot, hMode, hPacks, prevPaths);
    nextInstalled[hid] = { mode: hMode, includePacks: hPacks, paths: installedPaths };
    console.log(`  [ok] Updated ${h.name} (${hMode}, ${installedPaths.length} items)`);
  }
  saveState({
    ...prevState,
    version: VERSION,
    updatedAt: new Date().toISOString(),
    installedByHarness: nextInstalled,
  });
  console.log(c.green(`\nKawsar-Stack updated cleanly to v${VERSION}.`));
}

async function main() {
  const rawArgs = process.argv.slice(2);
  if (rawArgs[0] === "run") {
    process.exit(runTool(rawArgs.slice(1)));
  }
  const opts = parseArgs(rawArgs);
  if (opts.version) {
    console.log(`kawsar-stack v${VERSION}`);
    return;
  }
  if (opts.help) {
    printHelp();
    return;
  }

  const prevState = loadState();
  const detectedItems = HARNESSES.map((h) => ({ ...h, detected: detectHarness(h) }));
  const detectedCount = detectedItems.filter((h) => h.detected).length;

  if (opts.uninstall) {
    uninstallAll(prevState);
    return;
  }

  if (opts.status) {
    console.log(c.bold(`Kawsar-Stack Status (package v${VERSION})`));
    console.log(`  Global store:  ${GLOBAL_DIR} (${fs.existsSync(GLOBAL_DIR) ? c.green("present") : c.dim("not installed")})`);
    if (prevState) {
      console.log(`  Installed ver: ${prevState.version} | Default mode: ${prevState.mode} | Packs: ${prevState.includePacks}`);
      console.log(`  Harnesses:     ${(prevState.harnesses || []).join(", ") || "none"}`);
    } else {
      console.log("  Installed ver: none (fresh install needed)");
    }
    console.log(`\n  Detected on this machine (${detectedCount}/${detectedItems.length}):`);
    for (const it of detectedItems.filter((x) => x.detected)) {
      console.log(`    - ${it.name} (${it.id})`);
    }
    return;
  }

  console.log(c.bold(c.cyan(`\nKawsar-Stack Installer v${VERSION}`)));
  console.log(c.dim(`Platform: ${process.platform} | Detected harnesses: ${detectedCount}/${detectedItems.length}`));

  let actionLabel = "FRESH INSTALL";
  if (prevState) {
    if (prevState.version !== VERSION) {
      actionLabel = `UPDATE (${prevState.version} -> ${VERSION})`;
      console.log(c.yellow(`\nUpdate detected (${prevState.version} -> ${VERSION}). Previously installed: ${(prevState.harnesses || []).join(", ")}`));
    } else {
      actionLabel = `REINSTALL / UPDATE (v${VERSION})`;
      console.log(c.green(`\nKawsar-Stack v${VERSION} is already installed for: ${(prevState.harnesses || []).join(", ")}`));
    }
  } else {
    console.log(c.green("\nFresh installation detected."));
  }

  if (opts.update) {
    if (!prevState || !(prevState.harnesses || []).length) {
      console.log(c.yellow("No previous installation found. Running fresh install for detected harnesses."));
      opts.yes = true;
    } else {
      console.log(c.bold(`\nUpdating global store and ${(prevState.harnesses || []).length} harness(es)...`));
      runQuickUpdate(prevState, detectedItems);
      return;
    }
  }

  if (prevState && !opts.yes && !opts.all && !opts.harnesses && !opts.mode) {
    const nextAction = await interactiveChoice("Existing installation found. Choose an action:", [
      { value: "quick-update", label: `Update existing installation (${prevState.mode})`, desc: `Refresh global store and ${(prevState.harnesses || []).length} configured harness(es)` },
      { value: "reconfigure", label: "Pick harnesses and install mode", desc: "Add or remove harnesses, or switch between SymLink and Copy" },
      { value: "uninstall", label: "Uninstall Kawsar-Stack", desc: "Remove all links, copies, and ~/.kawsar-stack" },
    ]);
    if (nextAction === "uninstall") {
      uninstallAll(prevState);
      return;
    }
    if (nextAction === "quick-update") {
      runQuickUpdate(prevState, detectedItems);
      return;
    }
  }

  let chosen = [];
  if (opts.harnesses) {
    for (const id of opts.harnesses) {
      const h = detectedItems.find((x) => x.id === id);
      if (!h) {
        console.error(c.red(`Unknown harness id: '${id}'. Valid IDs: ${HARNESSES.map((x) => x.id).join(", ")}`));
        process.exit(2);
      }
      chosen.push(h);
    }
  } else if (opts.all) {
    chosen = detectedItems;
  } else if (opts.yes) {
    chosen = detectedItems.filter((h) => h.detected);
    if (chosen.length === 0) chosen = detectedItems.filter((h) => h.id === "universal-agents");
  } else {
    chosen = await interactiveMultiSelect(detectedItems, prevState);
  }

  if (chosen.length === 0) {
    console.log(c.yellow("No harnesses selected. Nothing installed."));
    return;
  }

  let mode = opts.mode;
  if (mode && mode !== "symlink" && mode !== "copy") {
    console.error(c.red(`Invalid --mode '${mode}'. Expected 'symlink' or 'copy'.`));
    process.exit(2);
  }
  if (!mode) {
    mode = opts.yes
      ? "symlink"
      : await interactiveChoice("Select Installation Method:", [
          {
            value: "symlink",
            label: "SymLink (Recommended)",
            desc: `Install once in ${GLOBAL_DIR} and point all chosen harnesses there for easy updates`,
          },
          {
            value: "copy",
            label: "Harness-Specific (Copy)",
            desc: "Copy files separately into each chosen harness (update each harness individually)",
          },
        ]);
  }

  console.log(c.bold(`\nInstalling Kawsar-Stack v${VERSION} (${mode === "symlink" ? "SymLink" : "Harness-Specific Copy"})...`));
  syncGlobalStore();
  console.log(`  [ok] Global store synced -> ${GLOBAL_DIR}`);

  const sourceRoot = mode === "symlink" ? GLOBAL_DIR : PKG_ROOT;
  const chosenIds = new Set(chosen.map((h) => h.id));

  // Preserve unaffected previous harnesses if --harnesses targeted a subset; clean dropped ones on full reconfigure
  const installedByHarness = {};
  if (prevState?.installedByHarness) {
    for (const [hid, entry] of Object.entries(prevState.installedByHarness)) {
      const prevPaths = Array.isArray(entry) ? entry : entry.paths || [];
      if (!chosenIds.has(hid)) {
        if (opts.harnesses) {
          installedByHarness[hid] = Array.isArray(entry)
            ? { mode: prevState.mode || "symlink", includePacks: prevState.includePacks ?? true, paths: prevPaths }
            : entry;
        } else {
          cleanOldPaths(prevPaths);
          console.log(`  [rm] Removed unselected harness: ${hid}`);
        }
      }
    }
  }

  let totalFallbacks = 0;
  for (const h of chosen) {
    const prevEntry = prevState?.installedByHarness?.[h.id];
    const prevPaths = Array.isArray(prevEntry) ? prevEntry : prevEntry?.paths || [];
    const { installedPaths, fallbackCopies } = installToHarness(h, sourceRoot, mode, opts.includePacks, prevPaths);
    installedByHarness[h.id] = { mode, includePacks: opts.includePacks, paths: installedPaths };
    totalFallbacks += fallbackCopies;
    console.log(`  [ok] ${h.name.padEnd(20)} -> ${installedPaths.length} items installed (${mode})`);
  }

  saveState({
    schema_version: "1.0.0",
    stack: "Kawsar-Stack",
    version: VERSION,
    mode,
    includePacks: opts.includePacks,
    globalDir: GLOBAL_DIR,
    harnesses: Object.keys(installedByHarness),
    installedAt: prevState?.installedAt || new Date().toISOString(),
    updatedAt: new Date().toISOString(),
    installedByHarness,
  });

  if (totalFallbacks > 0) {
    console.log(c.yellow(`\nNote: ${totalFallbacks} file symlink(s) fell back to copy due to OS symlink permissions.`));
  }

  console.log(c.green(c.bold(`\nDone: Kawsar-Stack v${VERSION} (${actionLabel}).`)));
  console.log("\nNext steps:");
  if (IS_WIN) {
    console.log(`  1. PowerShell: $env:KAWSAR_STACK_DIR = "${GLOBAL_DIR}" (or run ${path.join(GLOBAL_DIR, "env.ps1")})`);
  } else {
    console.log(`  1. Add to your shell profile: export KAWSAR_STACK_DIR="${GLOBAL_DIR}"`);
  }
  console.log("  2. Start any session with: /ks-mode <your task>");
  console.log("  3. Update later with: npm install -g kawsar-stack && kawsar-stack --update\n");
}

main()
  .catch((err) => {
    console.error(c.red(`ERROR: ${err.message || err}`));
    process.exitCode = 1;
  })
  .finally(() => {
    if (_sharedRl) _sharedRl.close();
  });
