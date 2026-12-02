#!/usr/bin/env node
/**
 * Kawsar-Stack global CLI installer and updater (Windows, macOS, Linux).
 * Zero dependencies. Canonical-store architecture:
 * - Detects 24 AI harnesses accurately across OSes
 * - Compiles harness-safe commands (no reserved frontmatter collisions) and SKILL.md slash commands
 * - De-clutters Antigravity (25 clean /ks-* command-skills + plugin rules) and wires OpenCode opencode.json instructions
 * - Supports SymLink (single global store with Windows junctions) and Harness-Specific Copy modes
 * - Safely configures KAWSAR_STACK_DIR and PATH in shell profiles (zero shell/PowerShell injection)
 */

import { spawnSync } from "node:child_process";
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
const VERSION = PKG_JSON.version || "0.2.0";

const IS_TEST_HOME = Boolean(process.env.KAWSAR_HOME_OVERRIDE);
const HOME = IS_TEST_HOME ? path.resolve(process.env.KAWSAR_HOME_OVERRIDE) : os.homedir();
const IS_WIN = process.platform === "win32";
const IS_MAC = process.platform === "darwin";
const GLOBAL_DIR = path.join(HOME, ".kawsar-stack");
const COMPILED_DIR = path.join(GLOBAL_DIR, ".compiled");
const STATE_FILE = path.join(GLOBAL_DIR, ".ks-install-state.json");

const ENV_START = "# >>> kawsar-stack >>>";
const ENV_END = "# <<< kawsar-stack <<<";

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

function assertSafeShellPath(p) {
  if (/[\n\r\0]/.test(String(p))) {
    throw new Error(`Refused path containing control characters: ${JSON.stringify(p)}`);
  }
  return String(p);
}

function shSingleQuote(val) {
  assertSafeShellPath(val);
  return `'${String(val).replace(/'/g, "'\\''")}'`;
}

function psSingleQuote(val) {
  assertSafeShellPath(val);
  return `'${String(val).replace(/'/g, "''")}'`;
}

function xdgConfig(...parts) {
  const base =
    !IS_TEST_HOME && IS_WIN && process.env.APPDATA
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
    detectApps: ["/Applications/Cursor.app"],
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
    detectDirs: [path.join(HOME, ".gemini", "config"), path.join(HOME, ".gemini", "antigravity")],
    detectBins: ["agy", "antigravity"],
    detectApps: ["/Applications/Antigravity.app"],
    cleanCommandSkillsOnly: true,
    targets: {
      // Antigravity 2.0 discovers global skills as first-class /<name> slash commands under ~/.gemini/config/skills/
      skills: path.join(HOME, ".gemini", "config", "skills"),
      antigravityPlugin: path.join(HOME, ".gemini", "config", "plugins", "kawsar-stack"),
    },
    legacyCleanupDirs: [
      path.join(HOME, ".gemini", "antigravity", "global_workflows"),
      path.join(HOME, ".gemini", "antigravity", "skills"),
      path.join(HOME, ".gemini", "antigravity", "agents"),
      path.join(HOME, ".gemini", "antigravity", "rules"),
    ],
  },
  {
    id: "opencode",
    name: "OpenCode",
    detectDirs: [xdgConfig("opencode"), path.join(HOME, ".opencode")],
    detectBins: ["opencode"],
    targets: {
      skills: path.join(xdgConfig("opencode"), "skills"),
      commands: path.join(xdgConfig("opencode"), "commands"),
      agents: path.join(xdgConfig("opencode"), "agents"),
      opencodeConfig: path.join(xdgConfig("opencode"), "opencode.json"),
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
    detectApps: ["/Applications/Windsurf.app"],
    targets: {
      skills: path.join(HOME, ".codeium", "windsurf", "skills"),
      commands: path.join(HOME, ".codeium", "windsurf", "global_workflows"),
      rules: path.join(HOME, ".codeium", "windsurf", "memories"),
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
    detectDirs: [path.join(HOME, ".gemini", "settings.json"), path.join(HOME, ".gemini", "GEMINI.md")],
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
    detectApps: ["/Applications/Trae.app"],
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
    detectApps: ["/Applications/Zed.app"],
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

const EXTRA_BIN_DIRS = IS_TEST_HOME
  ? []
  : IS_WIN
    ? [
        process.env.APPDATA ? path.join(process.env.APPDATA, "npm") : "",
        process.env.LOCALAPPDATA ? path.join(process.env.LOCALAPPDATA, "Programs") : "",
      ].filter(Boolean)
    : [
        path.join(HOME, ".local", "bin"),
        path.join(HOME, ".npm-global", "bin"),
        "/usr/local/bin",
        "/opt/homebrew/bin",
      ];

const PATH_DIRS = Array.from(
  new Set([
    ...(process.env.PATH || "")
      .split(path.delimiter)
      .map((d) => d.trim().replace(/^"+|"+$/g, ""))
      .filter(Boolean),
    ...EXTRA_BIN_DIRS,
  ])
);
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
  if (h.detectDirs.some((d) => fs.existsSync(d))) return true;
  if ((h.detectBins || []).some((b) => binExists(b))) return true;
  if (IS_MAC && !IS_TEST_HOME && (h.detectApps || []).some((a) => fs.existsSync(a))) return true;
  return false;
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

function parseSimpleFrontmatter(raw) {
  const norm = raw.replace(/^\uFEFF/, "").replace(/\r\n/g, "\n");
  const m = norm.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
  if (!m) return { fm: {}, body: norm };
  const fm = {};
  for (const line of m[1].split("\n")) {
    const kv = line.match(/^([A-Za-z0-9_-]+):\s*(.+)$/);
    if (kv) fm[kv[1]] = kv[2].trim().replace(/^["']|["']$/g, "");
  }
  return { fm, body: m[2] };
}

function yamlStr(val) {
  return JSON.stringify(String(val || "").replace(/\s+/g, " ").trim());
}

function collectKnownKsSlugs(baseDir) {
  const slugs = new Set(["ks-system", "ks-modes", "ks-common"]);
  const scanDirs = [
    path.join(baseDir, "COMMANDS"),
    path.join(baseDir, "SKILLS"),
    path.join(baseDir, "AGENTS"),
    path.join(baseDir, "AGENTS", "stack-reviewers"),
  ];
  for (const d of scanDirs) {
    if (!fs.existsSync(d)) continue;
    for (const ent of fs.readdirSync(d)) {
      if (ent.startsWith("ks-")) {
        slugs.add(ent);
        slugs.add(ent.replace(/\.md$/, ""));
      }
    }
  }
  const packsDir = path.join(baseDir, "PACKS");
  if (fs.existsSync(packsDir)) {
    for (const ent of fs.readdirSync(packsDir)) {
      slugs.add(`ks-pack-${ent}`);
    }
  }
  return slugs;
}

/**
 * Compile harness-safe commands, skills (including all 25 /ks-* slash-command skills),
 * agents, OpenCode rules bundle, and Antigravity plugin bundle inside ~/.kawsar-stack/.compiled/.
 */
function compileCanonicalAssets(baseDir) {
  const compDir = path.join(baseDir, ".compiled");
  rmSafe(compDir);
  const compCommands = path.join(compDir, "commands");
  const compCmdSkills = path.join(compDir, "command-skills");
  const compSkills = path.join(compDir, "skills");
  const compPacks = path.join(compDir, "packs");
  const compAgents = path.join(compDir, "agents");
  const compAgyPlugin = path.join(compDir, "antigravity-plugin");

  fs.mkdirSync(compCommands, { recursive: true });
  fs.mkdirSync(compCmdSkills, { recursive: true });
  fs.mkdirSync(compSkills, { recursive: true });
  fs.mkdirSync(compPacks, { recursive: true });
  fs.mkdirSync(compAgents, { recursive: true });
  fs.mkdirSync(path.join(compAgyPlugin, "rules"), { recursive: true });

  // 1. Compile all 25 COMMANDS/ks-*.md into harness-safe commands + concise command-skills
  const cmdsSrc = path.join(baseDir, "COMMANDS");
  for (const fname of fs.readdirSync(cmdsSrc).sort()) {
    if (!fname.startsWith("ks-") || !fname.endsWith(".md")) continue;
    const slug = fname.replace(/\.md$/, "");
    const raw = fs.readFileSync(path.join(cmdsSrc, fname), "utf8");
    const { fm, body } = parseSimpleFrontmatter(raw);
    const desc = fm.description || `Run Kawsar-Stack /${slug} workflow.`;
    const bodyWithArgs = body.includes("$ARGUMENTS") ? body.trim() : `${body.trim()}\n\n## Input\n$ARGUMENTS`;

    // (a) Clean command markdown (OpenCode / Claude Code / Cursor / Codex / Windsurf safe)
    const cmdOut = `---\ndescription: ${yamlStr(desc)}\n---\n\n${bodyWithArgs}\n`;
    fs.writeFileSync(path.join(compCommands, fname), cmdOut, "utf8");

    // (b) Clean SKILL.md (Antigravity 2.0 / Agent Skills spec - concise description saves ~260 tok/turn)
    const skillDir = path.join(compCmdSkills, slug);
    fs.mkdirSync(skillDir, { recursive: true });
    const skillBody = body.replace(/\n## Input\n\$ARGUMENTS\s*$/, "").trim();
    const skillOut = `---\nname: ${slug}\ndescription: ${yamlStr(desc)}\n---\n\n${skillBody}\n`;
    fs.writeFileSync(path.join(skillDir, "SKILL.md"), skillOut, "utf8");
  }

  // 2. Compile SKILLS/ks-*/SKILL.md
  const skillsSrc = path.join(baseDir, "SKILLS");
  for (const d of fs.readdirSync(skillsSrc, { withFileTypes: true })) {
    if (!d.isDirectory() || !d.name.startsWith("ks-")) continue;
    const srcSkill = path.join(skillsSrc, d.name, "SKILL.md");
    if (!fs.existsSync(srcSkill)) continue;
    const { fm, body } = parseSimpleFrontmatter(fs.readFileSync(srcSkill, "utf8"));
    const dstDir = path.join(compSkills, d.name);
    copyRecursive(path.join(skillsSrc, d.name), dstDir);
    const out = `---\nname: ${d.name}\ndescription: ${yamlStr(fm.description || d.name)}\n---\n\n${body.trim()}\n`;
    fs.writeFileSync(path.join(dstDir, "SKILL.md"), out, "utf8");
  }

  // 3. Compile PACKS/*/SKILL.md as ks-pack-<name>/SKILL.md
  const packsSrc = path.join(baseDir, "PACKS");
  for (const d of fs.readdirSync(packsSrc, { withFileTypes: true })) {
    if (!d.isDirectory()) continue;
    const srcPack = path.join(packsSrc, d.name, "SKILL.md");
    if (!fs.existsSync(srcPack)) continue;
    const slug = `ks-pack-${d.name}`;
    const { fm, body } = parseSimpleFrontmatter(fs.readFileSync(srcPack, "utf8"));
    const dstDir = path.join(compPacks, slug);
    copyRecursive(path.join(packsSrc, d.name), dstDir);
    const out = `---\nname: ${slug}\ndescription: ${yamlStr(fm.description || slug)}\n---\n\n${body.trim()}\n`;
    fs.writeFileSync(path.join(dstDir, "SKILL.md"), out, "utf8");
  }

  // 4. Compile AGENTS/**/*.md with clean `description:` + `mode: subagent`
  const agentsSrc = path.join(baseDir, "AGENTS");
  const agentFiles = [];
  for (const f of fs.readdirSync(agentsSrc)) {
    if (f.endsWith(".md")) agentFiles.push(path.join(agentsSrc, f));
  }
  const stackRevSrc = path.join(agentsSrc, "stack-reviewers");
  if (fs.existsSync(stackRevSrc)) {
    for (const f of fs.readdirSync(stackRevSrc)) {
      if (f.endsWith(".md")) agentFiles.push(path.join(stackRevSrc, f));
    }
  }
  for (const af of agentFiles) {
    const { fm, body } = parseSimpleFrontmatter(fs.readFileSync(af, "utf8"));
    const desc = fm.description || fm.role || path.basename(af, ".md");
    const out = `---\ndescription: ${yamlStr(desc)}\nmode: subagent\n---\n\n${body.trim()}\n`;
    fs.writeFileSync(path.join(compAgents, path.basename(af)), out, "utf8");
  }

  // 5. Compile always-on rules bundle for Antigravity plugin AND OpenCode instructions
  const coreSys = parseSimpleFrontmatter(fs.readFileSync(path.join(baseDir, "CORE", "KS-SYSTEM.md"), "utf8")).body.trim();
  const coreModes = parseSimpleFrontmatter(fs.readFileSync(path.join(baseDir, "CORE", "KS-MODES.md"), "utf8")).body.trim();
  const commonRules = parseSimpleFrontmatter(fs.readFileSync(path.join(baseDir, "RULES", "common.md"), "utf8")).body.trim();
  const combinedRules = `${coreSys}\n\n---\n\n${coreModes}\n\n---\n\n${commonRules}\n`;

  const pluginJson = {
    name: "kawsar-stack",
    author: { name: "Dihaz Kawsar", url: "https://github.com/Dihaz-Kawsar" },
    homepage: "https://github.com/Dihaz-Kawsar/kawsar-stack",
    repository: "https://github.com/Dihaz-Kawsar/kawsar-stack",
  };
  fs.writeFileSync(path.join(compAgyPlugin, "plugin.json"), JSON.stringify(pluginJson, null, 2) + "\n", "utf8");
  fs.writeFileSync(path.join(compAgyPlugin, "rules", "AGENTS.md"), combinedRules, "utf8");
  fs.writeFileSync(path.join(compDir, "opencode-rules.md"), combinedRules, "utf8");

  return compDir;
}

function wireOpencodeInstructions(configPath, rulesPath) {
  fs.mkdirSync(path.dirname(configPath), { recursive: true });
  let cfg = {};
  if (fs.existsSync(configPath)) {
    try {
      const parsed = JSON.parse(fs.readFileSync(configPath, "utf8"));
      if (parsed && typeof parsed === "object" && !Array.isArray(parsed)) {
        cfg = parsed;
      } else {
        console.warn(c.yellow(`  [warn] Skipped ${configPath}: root JSON is not an object.`));
        return false;
      }
    } catch {
      console.warn(c.yellow(`  [warn] Skipped ${configPath}: invalid JSON (left untouched).`));
      return false;
    }
  }
  const existing = Array.isArray(cfg.instructions) ? cfg.instructions.slice() : [];
  if (!existing.includes(rulesPath)) {
    existing.push(rulesPath);
    cfg.instructions = existing;
    fs.writeFileSync(configPath, JSON.stringify(cfg, null, 2) + "\n", "utf8");
    return true;
  }
  return false;
}

function unwireOpencodeInstructions(configPath, rulesPath) {
  if (!fs.existsSync(configPath)) return false;
  try {
    const cfg = JSON.parse(fs.readFileSync(configPath, "utf8"));
    if (!cfg || typeof cfg !== "object" || !Array.isArray(cfg.instructions)) return false;
    const next = cfg.instructions.filter((p) => p !== rulesPath && !String(p).endsWith("opencode-rules.md"));
    if (next.length === cfg.instructions.length) return false;
    if (next.length === 0) delete cfg.instructions;
    else cfg.instructions = next;
    fs.writeFileSync(configPath, JSON.stringify(cfg, null, 2) + "\n", "utf8");
    return true;
  } catch {
    return false;
  }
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
  compileCanonicalAssets(GLOBAL_DIR);
  const posixGlobal = GLOBAL_DIR.replace(/\\/g, "/");
  fs.writeFileSync(path.join(GLOBAL_DIR, "env.sh"), `export KAWSAR_STACK_DIR=${shSingleQuote(posixGlobal)}\n`, "utf8");
  fs.writeFileSync(path.join(GLOBAL_DIR, "env.ps1"), `$env:KAWSAR_STACK_DIR = ${psSingleQuote(GLOBAL_DIR)}\n`, "utf8");
}

function detectNpmBinDir() {
  if (IS_TEST_HOME) return path.join(HOME, ".local", "bin");
  try {
    const argvDir = path.dirname(path.resolve(process.argv[1] || ""));
    if (argvDir && path.basename(argvDir) === "bin" && argvDir !== path.join(PKG_ROOT, "bin")) {
      return argvDir;
    }
  } catch {
    // fallback
  }
  if (process.env.npm_config_prefix) {
    const pref = process.env.npm_config_prefix.trim();
    if (pref) return IS_WIN ? pref : path.join(pref, "bin");
  }
  try {
    const res = spawnSync(IS_WIN ? "npm.cmd" : "npm", ["prefix", "-g"], {
      encoding: "utf8",
      timeout: 3000,
      windowsHide: true,
      shell: IS_WIN,
    });
    if (res.status === 0 && res.stdout.trim()) {
      const prefix = res.stdout.trim();
      return IS_WIN ? prefix : path.join(prefix, "bin");
    }
  } catch {
    // ignore
  }
  return IS_WIN ? (process.env.APPDATA ? path.join(process.env.APPDATA, "npm") : "") : path.join(HOME, ".local", "bin");
}

function upsertManagedBlock(filePath, blockContent) {
  fs.mkdirSync(path.dirname(filePath), { recursive: true });
  let existing = "";
  if (fs.existsSync(filePath)) {
    existing = fs.readFileSync(filePath, "utf8");
  }
  const blockRe = new RegExp(`\\n?${ENV_START}[\\s\\S]*?${ENV_END}\\n?`, "g");
  const stripped = existing.replace(blockRe, "\n").replace(/\n+$/, "");
  const next = stripped ? `${stripped}\n\n${blockContent}\n` : `${blockContent}\n`;
  if (next !== existing) {
    fs.writeFileSync(filePath, next, "utf8");
    return true;
  }
  return false;
}

function removeManagedBlock(filePath) {
  if (!fs.existsSync(filePath)) return false;
  const existing = fs.readFileSync(filePath, "utf8");
  const blockRe = new RegExp(`\\n?${ENV_START}[\\s\\S]*?${ENV_END}\\n?`, "g");
  if (!blockRe.test(existing)) return false;
  const cleaned = existing.replace(blockRe, "\n").replace(/\n{3,}/g, "\n\n").trimEnd();
  fs.writeFileSync(filePath, cleaned ? `${cleaned}\n` : "", "utf8");
  return true;
}

function configureShellEnv() {
  const npmBin = detectNpmBinDir();
  const updatedFiles = [];

  if (IS_WIN) {
    if (!IS_TEST_HOME) {
      // Static PowerShell script reading paths strictly from env vars (zero command injection)
      const psScript = [
        "[Environment]::SetEnvironmentVariable('KAWSAR_STACK_DIR', $env:KS_DIR, 'User')",
        "if ($env:KS_BIN) { $p = [Environment]::GetEnvironmentVariable('Path', 'User'); if (-not $p) { $p = '' }; $parts = $p -split ';' | Where-Object { $_ }; if ($parts -notcontains $env:KS_BIN) { [Environment]::SetEnvironmentVariable('Path', (($parts + $env:KS_BIN) -join ';'), 'User') } }",
      ].join("; ");
      for (const sh of ["pwsh", "powershell.exe"]) {
        const res = spawnSync(sh, ["-NoProfile", "-NonInteractive", "-Command", psScript], {
          stdio: "ignore",
          timeout: 5000,
          windowsHide: true,
          env: { ...process.env, KS_DIR: GLOBAL_DIR, KS_BIN: npmBin || "" },
        });
        if (res.status === 0) {
          updatedFiles.push("Windows User Environment (KAWSAR_STACK_DIR + PATH)");
          break;
        }
      }
    }
    const psBlock = [
      ENV_START,
      `$env:KAWSAR_STACK_DIR = ${psSingleQuote(GLOBAL_DIR)}`,
      npmBin
        ? `$ksBin = ${psSingleQuote(npmBin)}; if (($env:PATH -split ';') -notcontains $ksBin) { $env:PATH = "$ksBin;$env:PATH" }`
        : "",
      ENV_END,
    ]
      .filter(Boolean)
      .join("\n");
    const psProfiles = [
      path.join(HOME, "Documents", "PowerShell", "Microsoft.PowerShell_profile.ps1"),
      path.join(HOME, "Documents", "WindowsPowerShell", "Microsoft.PowerShell_profile.ps1"),
    ];
    for (const psProfile of psProfiles) {
      if (upsertManagedBlock(psProfile, psBlock)) updatedFiles.push(psProfile);
    }
    return updatedFiles;
  }

  const posixGlobal = GLOBAL_DIR.replace(/\\/g, "/");
  const posixBin = (npmBin || "").replace(/\\/g, "/");
  const shBlock = [
    ENV_START,
    `export KAWSAR_STACK_DIR=${shSingleQuote(posixGlobal)}`,
    posixBin
      ? `_ks_bin=${shSingleQuote(posixBin)}; case ":$PATH:" in *":$_ks_bin:"*) ;; *) export PATH="$_ks_bin:$PATH" ;; esac; unset _ks_bin`
      : "",
    ENV_END,
  ]
    .filter(Boolean)
    .join("\n");

  const candidates = [path.join(HOME, ".bashrc"), path.join(HOME, ".zshrc"), path.join(HOME, ".profile")];
  const existing = candidates.filter((p) => fs.existsSync(p));
  if (existing.length === 0) {
    const shell = process.env.SHELL || "";
    existing.push(shell.includes("zsh") || IS_MAC ? path.join(HOME, ".zshrc") : path.join(HOME, ".bashrc"));
  }
  for (const rc of existing) {
    if (upsertManagedBlock(rc, shBlock)) updatedFiles.push(rc);
  }

  const fishDir = path.join(HOME, ".config", "fish");
  if (fs.existsSync(fishDir)) {
    const fishCfg = path.join(fishDir, "config.fish");
    const fishBlock = [
      ENV_START,
      `set -gx KAWSAR_STACK_DIR ${shSingleQuote(posixGlobal)}`,
      posixBin ? `fish_add_path -g ${shSingleQuote(posixBin)}` : "",
      ENV_END,
    ]
      .filter(Boolean)
      .join("\n");
    if (upsertManagedBlock(fishCfg, fishBlock)) updatedFiles.push(fishCfg);
  }

  return updatedFiles;
}

function unconfigureShellEnv() {
  const cleaned = [];
  const files = IS_WIN
    ? [
        path.join(HOME, "Documents", "PowerShell", "Microsoft.PowerShell_profile.ps1"),
        path.join(HOME, "Documents", "WindowsPowerShell", "Microsoft.PowerShell_profile.ps1"),
      ]
    : [
        path.join(HOME, ".bashrc"),
        path.join(HOME, ".zshrc"),
        path.join(HOME, ".profile"),
        path.join(HOME, ".config", "fish", "config.fish"),
      ];
  for (const f of files) {
    if (removeManagedBlock(f)) cleaned.push(f);
  }
  if (IS_WIN && !IS_TEST_HOME) {
    const psClean = [
      "[Environment]::SetEnvironmentVariable('KAWSAR_STACK_DIR', $null, 'User')",
      "if ($env:KS_BIN) { $p = [Environment]::GetEnvironmentVariable('Path', 'User'); if ($p) { $next = ($p -split ';' | Where-Object { $_ -and $_ -ne $env:KS_BIN }) -join ';'; [Environment]::SetEnvironmentVariable('Path', $next, 'User') } }",
    ].join("; ");
    for (const sh of ["pwsh", "powershell.exe"]) {
      const res = spawnSync(sh, ["-NoProfile", "-NonInteractive", "-Command", psClean], {
        stdio: "ignore",
        timeout: 5000,
        windowsHide: true,
        env: { ...process.env, KS_BIN: path.join(GLOBAL_DIR, "bin") },
      });
      if (res.status === 0) {
        cleaned.push("Windows User Environment (KAWSAR_STACK_DIR)");
        break;
      }
    }
  }
  return cleaned;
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

function cleanLegacyKsEntries(dirs, knownSlugs) {
  for (const dir of dirs || []) {
    if (!fs.existsSync(dir)) continue;
    try {
      for (const entry of fs.readdirSync(dir)) {
        const stem = entry.replace(/\.md$/, "");
        if (knownSlugs.has(entry) || knownSlugs.has(stem)) {
          rmSafe(path.join(dir, entry));
        }
      }
    } catch {
      // ignore unreadable dir
    }
  }
}

function installToHarness(harness, sourceRoot, mode, includePacks, allSkills, prevPaths = []) {
  const knownSlugs = collectKnownKsSlugs(sourceRoot);
  cleanOldPaths(prevPaths);
  cleanLegacyKsEntries(harness.legacyCleanupDirs, knownSlugs);

  const compDir = path.join(sourceRoot, ".compiled");
  if (!fs.existsSync(compDir)) {
    compileCanonicalAssets(sourceRoot);
  }

  const installedPaths = [];
  let fallbackCopies = 0;

  const track = (src, dst) => {
    const res = linkOrCopyItem(src, dst, mode);
    if (res === "copy-fallback") fallbackCopies += 1;
    installedPaths.push(dst);
  };

  if (harness.targets.skills) {
    const onlyCleanCmdSkills = Boolean(harness.cleanCommandSkillsOnly) && !allSkills;

    // On Antigravity upgrade from v0.1.1 (which installed 57 overlapping skills), clean out known internal/pack slugs
    if (onlyCleanCmdSkills && fs.existsSync(harness.targets.skills)) {
      const cmdSlugs = new Set(fs.readdirSync(path.join(compDir, "command-skills")));
      for (const entry of fs.readdirSync(harness.targets.skills)) {
        if (knownSlugs.has(entry) && !cmdSlugs.has(entry)) {
          rmSafe(path.join(harness.targets.skills, entry));
        }
      }
    }

    if (!harness.targets.commands) {
      const cmdSkillsSrc = path.join(compDir, "command-skills");
      for (const d of fs.readdirSync(cmdSkillsSrc, { withFileTypes: true })) {
        if (d.isDirectory() && d.name.startsWith("ks-")) {
          track(path.join(cmdSkillsSrc, d.name), path.join(harness.targets.skills, d.name));
        }
      }
    }

    if (!onlyCleanCmdSkills) {
      const skillsSrc = path.join(compDir, "skills");
      for (const d of fs.readdirSync(skillsSrc, { withFileTypes: true })) {
        if (d.isDirectory() && d.name.startsWith("ks-")) {
          track(path.join(skillsSrc, d.name), path.join(harness.targets.skills, d.name));
        }
      }

      if (includePacks) {
        const packsSrc = path.join(compDir, "packs");
        for (const d of fs.readdirSync(packsSrc, { withFileTypes: true })) {
          if (d.isDirectory() && d.name.startsWith("ks-pack-")) {
            track(path.join(packsSrc, d.name), path.join(harness.targets.skills, d.name));
          }
        }
      }
    }
  }

  if (harness.targets.commands) {
    const cmdsSrc = path.join(compDir, "commands");
    for (const f of fs.readdirSync(cmdsSrc)) {
      if (f.startsWith("ks-") && f.endsWith(".md")) {
        track(path.join(cmdsSrc, f), path.join(harness.targets.commands, f));
      }
    }
  }

  if (harness.targets.agents) {
    const agentsSrc = path.join(compDir, "agents");
    for (const f of fs.readdirSync(agentsSrc)) {
      if (f.endsWith(".md")) {
        track(path.join(agentsSrc, f), path.join(harness.targets.agents, f));
      }
    }
  }

  if (harness.targets.antigravityPlugin) {
    track(path.join(compDir, "antigravity-plugin"), harness.targets.antigravityPlugin);
  } else if (harness.targets.opencodeConfig) {
    const rulesPath = path.join(compDir, "opencode-rules.md");
    wireOpencodeInstructions(harness.targets.opencodeConfig, rulesPath);
  } else if (harness.targets.rules) {
    track(path.join(sourceRoot, "CORE", "KS-SYSTEM.md"), path.join(harness.targets.rules, "ks-system.md"));
    track(path.join(sourceRoot, "CORE", "KS-MODES.md"), path.join(harness.targets.rules, "ks-modes.md"));
    track(path.join(sourceRoot, "RULES", "common.md"), path.join(harness.targets.rules, "ks-common.md"));
  } else if (harness.targets.skills) {
    const sysSkillDir = path.join(compDir, "ks-system-skill");
    fs.mkdirSync(sysSkillDir, { recursive: true });
    const coreSys = parseSimpleFrontmatter(fs.readFileSync(path.join(sourceRoot, "CORE", "KS-SYSTEM.md"), "utf8")).body.trim();
    fs.writeFileSync(
      path.join(sysSkillDir, "SKILL.md"),
      `---\nname: ks-system\ndescription: "Always-on Kawsar-Stack core operating constitution."\n---\n\n${coreSys}\n`,
      "utf8"
    );
    track(sysSkillDir, path.join(harness.targets.skills, "ks-system"));
  }

  return { installedPaths, fallbackCopies };
}

function uninstallAll(state) {
  let removed = 0;
  const knownSlugs = collectKnownKsSlugs(fs.existsSync(GLOBAL_DIR) ? GLOBAL_DIR : PKG_ROOT);
  if (state && state.installedByHarness) {
    for (const entry of Object.values(state.installedByHarness)) {
      const paths = Array.isArray(entry) ? entry : entry.paths || [];
      removed += cleanOldPaths(paths);
    }
  }
  for (const h of HARNESSES) {
    cleanLegacyKsEntries(h.legacyCleanupDirs, knownSlugs);
    if (h.targets.opencodeConfig) {
      unwireOpencodeInstructions(h.targets.opencodeConfig, path.join(COMPILED_DIR, "opencode-rules.md"));
    }
  }
  const cleanedEnv = unconfigureShellEnv();
  rmSafe(GLOBAL_DIR);
  console.log(c.green(`Uninstalled Kawsar-Stack (${removed} harness entries + ${GLOBAL_DIR}).`));
  if (cleanedEnv.length) {
    console.log(`  [rm] Cleaned shell env block from: ${cleanedEnv.join(", ")}`);
  }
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
    console.log("\n" + c.bold(`Available AI Harnesses (${items.length}):`));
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
        const padded = it.name.padEnd(22);
        const label = idx === cursor ? c.bold(padded) : padded;
        console.log(`  ${pointer} ${box} ${label}${det}${prev}`);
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
    allSkills: false,
    configureEnv: true,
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
    else if (a === "--with-packs") opts.includePacks = true;
    else if (a === "--all-skills") opts.allSkills = true;
    else if (a === "--no-env") opts.configureEnv = false;
    else if (a === "--mode") {
      if (!argv[i + 1] || argv[i + 1].startsWith("-")) {
        console.error(c.red("ERROR: --mode requires a value ('symlink' or 'copy')."));
        process.exit(2);
      }
      opts.mode = argv[++i].toLowerCase();
    } else if (a === "--harnesses") {
      if (!argv[i + 1] || argv[i + 1].startsWith("-")) {
        console.error(c.red("ERROR: --harnesses requires a comma-separated list of harness IDs."));
        process.exit(2);
      }
      opts.harnesses = Array.from(new Set(argv[++i].split(",").map((s) => s.trim()).filter(Boolean)));
    } else {
      console.error(c.red(`ERROR: Unknown option '${a}'. Run 'kawsar-stack --help' for usage.`));
      process.exit(2);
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
  kawsar-stack --uninstall           Remove all Kawsar-Stack links, copies, shell env, and ~/.kawsar-stack
  kawsar-stack run <tool> [args...]  Run any Kawsar-Stack script (lookup, dispatch, lint, gate, etc.)

Options:
  -y, --yes                          Accept detected harnesses + SymLink mode
  --all                              Select all 24 supported harnesses
  --harnesses <id1,id2,...>          Comma-separated harness IDs (e.g. antigravity,opencode,claude-code)
  --mode <symlink|copy>              1. symlink (global store) or 2. copy (harness-specific)
  --all-skills                       Install internal skills + packs as top-level skills in Antigravity too
  --no-packs                         Skip installing 14 domain packs as top-level skills
  --no-env                           Skip automatic shell PATH / KAWSAR_STACK_DIR setup
  -v, --version                      Print version
  -h, --help                         Show this help
`);
}

function runQuickUpdate(prevState, detectedItems, configureEnv, overrideAllSkills) {
  syncGlobalStore();
  const nextInstalled = {};
  for (const hid of prevState.harnesses || []) {
    const h = detectedItems.find((x) => x.id === hid);
    if (!h) continue;
    const prevEntry = prevState.installedByHarness?.[hid];
    const hMode = prevEntry && !Array.isArray(prevEntry) ? prevEntry.mode : prevState.mode || "symlink";
    const hPacks = prevEntry && !Array.isArray(prevEntry) ? prevEntry.includePacks : prevState.includePacks ?? true;
    const hAllSkills = overrideAllSkills || Boolean(prevEntry && !Array.isArray(prevEntry) ? prevEntry.allSkills : prevState.allSkills);
    const prevPaths = Array.isArray(prevEntry) ? prevEntry : prevEntry?.paths || [];
    const { installedPaths } = installToHarness(h, GLOBAL_DIR, hMode, hPacks, hAllSkills, prevPaths);
    nextInstalled[hid] = { mode: hMode, includePacks: hPacks, allSkills: hAllSkills, paths: installedPaths };
    console.log(`  [ok] Updated ${h.name} (${hMode}, ${installedPaths.length} items)`);
  }
  if (configureEnv) {
    const envFiles = configureShellEnv();
    if (envFiles.length) console.log(`  [ok] Shell PATH & KAWSAR_STACK_DIR updated: ${envFiles.join(", ")}`);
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
    process.exitCode = runTool(rawArgs.slice(1));
    return;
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
      runQuickUpdate(prevState, detectedItems, opts.configureEnv, opts.allSkills);
      return;
    }
  }

  if (prevState && !opts.yes && !opts.all && !opts.harnesses && !opts.mode) {
    const nextAction = await interactiveChoice("Existing installation found. Choose an action:", [
      { value: "quick-update", label: `Update existing installation (${prevState.mode})`, desc: `Refresh global store and ${(prevState.harnesses || []).length} configured harness(es)` },
      { value: "reconfigure", label: "Pick harnesses and install mode", desc: "Add or remove harnesses, or switch between SymLink and Copy" },
      { value: "uninstall", label: "Uninstall Kawsar-Stack", desc: "Remove all links, copies, shell env, and ~/.kawsar-stack" },
    ]);
    if (nextAction === "uninstall") {
      uninstallAll(prevState);
      return;
    }
    if (nextAction === "quick-update") {
      runQuickUpdate(prevState, detectedItems, opts.configureEnv, opts.allSkills);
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
  console.log(`  [ok] Global store synced & compiled -> ${GLOBAL_DIR}`);

  const chosenIds = new Set(chosen.map((h) => h.id));
  const installedByHarness = {};
  if (prevState?.installedByHarness) {
    for (const [hid, entry] of Object.entries(prevState.installedByHarness)) {
      const prevPaths = Array.isArray(entry) ? entry : entry.paths || [];
      if (!chosenIds.has(hid)) {
        if (opts.harnesses) {
          installedByHarness[hid] = Array.isArray(entry)
            ? { mode: prevState.mode || "symlink", includePacks: prevState.includePacks ?? true, allSkills: false, paths: prevPaths }
            : entry;
        } else {
          cleanOldPaths(prevPaths);
          const unselectedHarness = HARNESSES.find((x) => x.id === hid);
          if (unselectedHarness?.targets.opencodeConfig) {
            unwireOpencodeInstructions(unselectedHarness.targets.opencodeConfig, path.join(COMPILED_DIR, "opencode-rules.md"));
          }
          console.log(`  [rm] Removed unselected harness: ${hid}`);
        }
      }
    }
  }

  let totalFallbacks = 0;
  for (const h of chosen) {
    const prevEntry = prevState?.installedByHarness?.[h.id];
    const prevPaths = Array.isArray(prevEntry) ? prevEntry : prevEntry?.paths || [];
    const { installedPaths, fallbackCopies } = installToHarness(h, GLOBAL_DIR, mode, opts.includePacks, opts.allSkills, prevPaths);
    installedByHarness[h.id] = { mode, includePacks: opts.includePacks, allSkills: opts.allSkills, paths: installedPaths };
    totalFallbacks += fallbackCopies;
    console.log(`  [ok] ${h.name.padEnd(20)} -> ${installedPaths.length} items installed (${mode})`);
  }

  let envFiles = [];
  if (opts.configureEnv) {
    envFiles = configureShellEnv();
    if (envFiles.length) {
      console.log(`  [ok] Auto-configured KAWSAR_STACK_DIR & PATH in: ${envFiles.join(", ")}`);
    } else {
      console.log("  [ok] Shell PATH & KAWSAR_STACK_DIR already configured");
    }
  }

  saveState({
    schema_version: "1.2.0",
    stack: "Kawsar-Stack",
    version: VERSION,
    mode,
    includePacks: opts.includePacks,
    allSkills: opts.allSkills,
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
  console.log("\nReady to use:");
  console.log("  - Open a new terminal (or restart your editor) so the updated PATH and skills load.");
  console.log("  - Start any session with: /ks-mode <your task> (or /ks-build, /ks-design, /ks-plan, /ks-migrate, /ks-slides)");
  console.log("  - Update anytime with: kawsar-stack --update\n");
}

main()
  .catch((err) => {
    console.error(c.red(`ERROR: ${err.message || err}`));
    process.exitCode = 1;
  })
  .finally(() => {
    if (_sharedRl) _sharedRl.close();
  });
