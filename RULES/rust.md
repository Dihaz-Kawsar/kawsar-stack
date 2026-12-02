---
id: rule-rust
name: Rust Rules
kind: rule
description: Non-negotiable engineering footguns and verification rules for Rust.
---

# Rust Rules

Extends `RULES/common.md`.

## Non-Negotiable Footguns
- Prefer borrowing over `.clone()`; ban `.unwrap()`/`.expect()` in production library/server paths.
- Use structured errors (`thiserror`/`anyhow`), exhaustive `match`, and document safety invariants on every `unsafe` block.

## Verification
- `cargo check` + `cargo clippy --all-targets` + `cargo test` (`> 0` executed).
