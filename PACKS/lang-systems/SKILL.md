---
id: pack-lang-systems
name: Go, Rust, C++ & .NET Pack
tier: pack
description: Systems language idioms, memory/concurrency safety, and verification workflows for Go, Rust, C++, and C#/F#.
triggers: [golang, go, rust, cargo, cpp, c++, csharp, dotnet, fsharp]
---

# Go, Rust, C++ & .NET Pack

## When to Use
Loaded on demand for Go, Rust, C/C++, or .NET (C#/F#) repositories.

## Core Practices
- **Go:** Wrap errors (`fmt.Errorf("...: %w", err)`), propagate `context.Context`, beware slice backing-array aliasing, `defer` inside loops, and typed-`nil` interface traps; table-driven tests.
- **Rust:** Prefer borrowing over `.clone()`; structured `thiserror`/`anyhow` errors; avoid `.unwrap()`/`.expect()` in production paths; document safety invariants on every `unsafe` block; check `Send`/`Sync` bounds.
- **C / C++:** RAII, smart pointers, `const`-correctness, avoid raw owning `new`/`delete` and UB (signed overflow, use-after-free, dangling references); compile with `-Wall -Wextra` and sanitizers (`-fsanitize=address,undefined`).
- **.NET (C#/F#):** Enable `<Nullable>enable</Nullable>`, pass `CancellationToken`, ban `async void` (except event handlers), dispose via `using`, use `AsNoTracking()` for read-only EF queries.

## Anti-Patterns
- Unbounded goroutines, panicking library code, unchecked C++ pointer arithmetic, `.Result`/`.Wait()` async deadlocks.

## Verification & Stop When
`go vet ./... && go test -race ./...` | `cargo check && cargo clippy && cargo test` | CMake/CTest + sanitizers | `dotnet build && dotnet test` pass (`> 0` tests).
