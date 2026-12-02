---
id: rule-java
name: Java Rules
kind: rule
description: Non-negotiable engineering footguns and verification rules for Java.
---

# Java Rules

Extends `RULES/common.md`.

## Non-Negotiable Footguns
- Prefer immutable records/DTOs and constructor injection; never use string concatenation in SQL/JPQL queries.
- Bound `@Transactional` scopes explicitly and guard against JPA lazy-loading / N+1 queries.

## Verification
- `./gradlew test` or `mvn test` (`> 0` executed).
