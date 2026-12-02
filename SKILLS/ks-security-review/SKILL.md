---
id: ks-security-review
name: Security Review & Boundary Hardening
tier: core
description: Practical OWASP, auth, secrets, injection, SSRF, deserialization, race-condition, and supply-chain security checklist.
triggers: [security, owasp, auth, secrets, injection, xss, ssrf, vulnerability]
---

# Security Review & Boundary Hardening

## When to Use
Any code touching auth, permissions, user input, SQL/shell/file paths, network requests, serialization, secrets, or dependencies.

## Checklist
1. **Secrets & Credentials:** Zero hardcoded keys, tokens, or private keys in code/diffs/logs; load from env/secret manager.
2. **Injection Defense:** Parameterized SQL/ORM queries; subprocess list args (`shell=False`); escape HTML/DOM outputs; guard against prototype pollution and template injection.
3. **Path, SSRF & Deserialization:** Canonicalize paths inside allowed root (`resolve()` + prefix check); block private/link-local/metadata IPs on user URLs (including redirect/DNS-rebinding); ban unsafe deserialization (`pickle.loads`, `yaml.load` without `SafeLoader`).
4. **Auth, Authz & Web Headers:** Enforce authentication AND object-level authorization (IDOR defense) on every sensitive action; verify CSRF/CORS/CSP and rate limiting on public endpoints.
5. **Concurrency & Supply Chain:** Check TOCTOU file/balance races; pin dependency versions/lockfiles; audit install scripts.
6. **Destructive-Action Guard:** Pause before `rm -rf`, `git push --force`, `DROP TABLE`, or production mutations.

## Stop When
Every modified trust boundary is verified and zero `CRITICAL`/`HIGH` findings remain.

## Rules
- Report findings in `structured-verdict-v1` with exact `file:line`, exploit path, and concrete fix.
