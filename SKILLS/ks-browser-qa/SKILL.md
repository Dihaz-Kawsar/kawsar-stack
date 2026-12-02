---
id: ks-browser-qa
name: Browser E2E & Click-Path QA
tier: core
description: Localhost-served browser verification, readiness polling, full click-path state audits, persistence checks, and zero-console-error verification.
triggers: [browser, playwright, e2e, qa, click path, ui test, screenshot]
---

# Browser E2E & Click-Path QA

## When to Use
Verifying web apps, forms, navigation flows, and interactive UI state end-to-end.

## Steps
1. **Prerequisite & localhost server:** Confirm browser driver availability first; if absent, report honestly (never fabricate screenshots). Always serve over `localhost`, never `file://`.
2. **Readiness polling (no blind `sleep`):** Wait for explicit DOM/network readiness selectors with bounded timeout before asserting or capturing screenshots.
3. **Full click-path & persistence audit:** Exercise every primary button, form submit, validation error state, modal, route transition, and **page reload persistence** where applicable.
4. **Zero-error assertions:** Assert zero `pageerror`, zero `console.error`, and zero unexpected `4xx`/`5xx` network responses. Use stable role/label/test-id locators.
5. **Cleanup:** Stop any temporary dev server started for testing before finishing.

## Stop When
All critical journeys pass with zero console/page/network errors.
- **2-Strike Rule:** After **2** failed retry cycles on the same failure, STOP and escalate to `SKILLS/ks-unstick/SKILL.md`.
