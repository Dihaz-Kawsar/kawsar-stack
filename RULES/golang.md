---
id: rule-golang
name: Go Rules
kind: rule
description: Non-negotiable engineering footguns and verification rules for Go.
---

# Go Rules

Extends `RULES/common.md`.

## Non-Negotiable Footguns
- Always check and wrap errors (`fmt.Errorf("...: %w", err)`); propagate `context.Context` into all I/O and goroutines.
- Watch slice backing-array aliasing, `defer` inside loops, typed-`nil` interface traps, and unclosed HTTP response bodies.

## Verification
- `gofmt -e` + `go vet ./...` + `go test -race ./...` (`> 0` executed).
