---
id: rule-csharp
name: C# / .NET Rules
kind: rule
description: Non-negotiable engineering footguns and verification rules for C# / .NET.
---

# C# / .NET Rules

Extends `RULES/common.md`.

## Non-Negotiable Footguns
- Enable `<Nullable>enable</Nullable>`, pass `CancellationToken` to async APIs, and dispose `IDisposable` via `using`.
- Ban `async void` (except event handlers) and `.Result`/`.Wait()` sync-over-async deadlocks.

## Verification
- `dotnet build` + `dotnet test` (`> 0` executed).
