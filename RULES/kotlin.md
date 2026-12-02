---
id: rule-kotlin
name: Kotlin Rules
kind: rule
description: Non-negotiable engineering footguns and verification rules for Kotlin.
---

# Kotlin Rules

Extends `RULES/common.md`.

## Non-Negotiable Footguns
- Use sealed classes/interfaces for state and structured concurrency (`CoroutineScope`, never `GlobalScope.launch`).
- Ban `!!` force-unwraps; explicitly handle nullable Java-interop platform types.

## Verification
- `./gradlew test` (`> 0` executed).
