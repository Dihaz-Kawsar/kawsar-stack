---
id: pack-lang-jvm-mobile
name: Java, Kotlin, Swift & Flutter Pack
tier: pack
description: JVM (Spring Boot, Quarkus, Kotlin) and mobile (Android, Swift/SwiftUI, Flutter/Dart) engineering patterns.
triggers: [java, spring, quarkus, kotlin, android, swift, swiftui, flutter, dart]
---

# Java, Kotlin, Swift & Flutter Pack

## When to Use
Loaded on demand for Java, Kotlin, Android, iOS/Swift, or Flutter/Dart projects.

## Core Practices
- **Java / Spring / Quarkus:** Constructor injection, immutable records/DTOs, explicit `@Transactional` boundaries, watch JPA/Hibernate lazy-loading & N+1 queries, parameterized JPQL/SQL only.
- **Kotlin / Android:** Structured concurrency (`viewModelScope`/`CoroutineScope`), sealed UI state, unidirectional data flow, explicitly annotate nullability at Kotlin–Java interop boundaries.
- **Swift / SwiftUI:** Value types (`struct`/`enum`), strict concurrency (`Sendable`, actors for shared mutable state), `[weak self]` to prevent closure retain cycles, zero force-unwraps (`!`) in production.
- **Flutter / Dart:** `const` constructors, immutable state, dispose `TextEditingController`/`AnimationController`/`StreamSubscription`, check `context.mounted` after `await`, keep `build()` pure.

## Anti-Patterns
- Field injection, `GlobalScope.launch`, force-unwrapping platform types, heavy I/O inside UI render/build methods.

## Verification & Stop When
`./gradlew test` / `mvn test` | `swift test` | `dart analyze && flutter test` pass (`> 0` executed).
