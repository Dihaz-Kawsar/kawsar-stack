---
id: rule-dart
name: Dart & Flutter Rules
kind: rule
description: Non-negotiable engineering footguns and verification rules for Dart & Flutter.
---

# Dart & Flutter Rules

Extends `RULES/common.md`.

## Non-Negotiable Footguns
- Use `const` constructors, sound null safety, and immutable state; keep `build()` pure and fast.
- Always dispose controllers/streams and check `context.mounted` after `await` before using `BuildContext`.

## Verification
- `dart analyze` + `flutter test` (`> 0` executed).
