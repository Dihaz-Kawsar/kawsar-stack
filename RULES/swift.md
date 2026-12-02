---
id: rule-swift
name: Swift Rules
kind: rule
description: Non-negotiable engineering footguns and verification rules for Swift.
---

# Swift Rules

Extends `RULES/common.md`.

## Non-Negotiable Footguns
- Default to value types (`struct`/`enum`); enforce `Sendable` and actors for shared mutable state.
- Ban `!` force-unwraps in production paths and guard closure captures (`[weak self]`) against retain cycles.

## Verification
- `swift test` (`> 0` executed).
