## What changed

<!-- Short summary of the problem and fix -->

## Checks

- [ ] `python3 -B SCRIPTS/build_registry.py --check`
- [ ] `python3 -B SCRIPTS/validate_stack.py`
- [ ] `node --check bin/kawsar-stack.mjs && node --check bin/ks-run.mjs`
- [ ] `npm pack --dry-run`
