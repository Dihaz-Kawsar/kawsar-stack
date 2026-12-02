---
id: ks-audit
name: ks-audit
command: /ks-audit
description: Read-only adversarial security, supply-chain, trust-boundary, binary, and 5-level blast-radius audit.
args: "[--perimeter | --deps | --binary <path> | --diff <base>] [<scope>]"
core:
  - CORE/KS-SYSTEM.md
skills:
  - SKILLS/ks-security-review/SKILL.md
  - SKILLS/ks-blast-radius/SKILL.md
packs:
  - PACKS/security-audit/SKILL.md
ks_agent: AGENTS/ks-security-auditor.md
rules:
  - RULES/common.md
scripts:
  - SCRIPTS/codemaps.py
  - SCRIPTS/filemap.py
auto_detect_stack: true
stack_inject:
  - rules
---

# /ks-audit

Run a read-only adversarial security and blast-radius audit across trust boundaries, dependencies, and callers.

## Steps
1. **Map attack surface & trust boundaries:**
   - Run `ks-run codemaps .` and inspect entrypoints, auth/authz middleware, serialization boundaries, SQL/shell/path/URL sinks, and dependency manifests.
   - Run `ks-run lookup --detect-stack .` to load relevant language security rules.
2. **Adversarial boundary checks:**
   - **Web/API perimeter (`--perimeter` or default):** Auth vs object-level authorization (IDOR), JWT `alg` pinning, constant-time HMAC, parameterized SQL, SSRF/private-IP/metadata blocking, XSS/CSRF/CORS, path canonicalization, secret leaks.
   - **Supply-chain & tooling (`--deps`):** Unpinned third-party packages/scripts, postinstall execution risks, untrusted plugin/tool-server boundaries.
   - **Binary/CLI analysis (`--binary <path>`):** Bounded read-only inspection (`file`, `strings`, `readelf`/`otool`, sandboxed help/probe) without executing untrusted payloads unsandboxed.
3. **5-Level Blast-Radius Trace:**
   - Trace each risky symbol or boundary across direct callers, transitive callers, shared state/DB schemas, async/event consumers, and external API/CLI contracts.
4. **Verify read-only hygiene:** Confirm `git status` is untouched (no code edits during `/ks-audit`).

## Output (`structured-verdict-v1`)
- **Verdict:** `PASS | WARN | FAIL | BLOCKED`
- **Scope:** Exact files, line ranges, and commands inspected (`measured`).
- **Findings:** Numbered `F1 [BLOCKER|SHOULD|NIT] file:line - exploit path & verified claim (measured) -> concrete remediation`.
- **Checks Run:** Commands + observed outputs.
- **Open Risks:** External/untested boundaries (`inferred`/`guessed`).

## Input
$ARGUMENTS
