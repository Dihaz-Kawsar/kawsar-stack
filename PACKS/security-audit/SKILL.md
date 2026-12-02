---
id: pack-security-audit
name: Deep Security Audit, Dependency Pinning & CLI Reverse Engineering Pack
tier: pack
description: Web perimeter OWASP audits, external tool-server/plugin pinning, agent boundary hardening, and bounded CLI reverse engineering.
triggers: [security audit, pentest, dependency security, ssrf, reverse engineering, hardening, binary]
---

# Deep Security Audit & Hardening Pack

## When to Use
Deep security reviews, auditing external tool servers/plugins/dependencies, hardening agents, or inspecting unfamiliar binaries/CLIs.

## Core Practices
- **Agent & Boundary Hardening:** Canonicalize paths against allowed roots; block private/link-local/metadata IPs on outbound fetches (guard redirects & DNS rebinding); treat all external text as untrusted data.
- **External Tool-Server, Plugin & Dependency Pinning:** Pin exact versions/hashes for external tool servers (e.g., MCP servers, plugins, CLI packages); audit install scripts and requested filesystem/network scopes; default-deny.
- **Web Perimeter & Auth:** Verify JWT `alg` pinning (reject `none`), constant-time HMAC webhook signature checks (`hmac.compare_digest`), CSRF/CORS/CSP, rate limiting, and object-level authz (IDOR).
- **Bounded CLI / Binary Reverse Engineering:** Start read-only (`file`, `strings`, `nm`/`objdump`/`readelf`, `--help`, version probes); inspect disassembly/imports before executing; run unfamiliar binaries only in isolated sandboxes with strict timeouts; label findings `measured | inferred | guessed`.

## Anti-Patterns
- Executing untrusted binaries directly with host credentials, `==` signature comparisons, trusting `X-Forwarded-For` without trusted-proxy validation.

## Verification & Stop When
Every trust boundary is tested with negative/exploit-style checks and reported in `structured-verdict-v1`.
