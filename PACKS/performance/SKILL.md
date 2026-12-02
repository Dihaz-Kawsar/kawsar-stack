---
id: pack-performance
name: Performance Profiling & Benchmark Vetting Pack
tier: pack
description: Scientific latency profiling (p50/p95/p99), stack profilers, memory-leak checks, and strict benchmark vetting checklists.
triggers: [performance, benchmark, latency, profiling, slow, optimize, memory leak]
---

# Performance Profiling & Benchmark Vetting Pack

## When to Use
Investigating slow code, memory leaks, or reporting any performance number.

## Core Practices
- **Profile First (Real Tools):** Python (`cProfile`, `tracemalloc`, `py-spy`), Go (`go test -bench . -cpuprofile`, `go tool pprof`), Node (`--cpu-prof`), Linux (`perf`), SQL (`EXPLAIN (ANALYZE, BUFFERS)`). Never optimize by guessing.
- **Algorithmic First:** Fix $O(n^2)$ loops, N+1 I/O, and redundant allocations before micro-optimizations.
- **Memory Leaks:** Measure RSS/heap growth across repeated steady-state cycles (never just 1 iteration).
- **Benchmark Vetting Checklist:** Before reporting *any* number, prove:
  1. **Limiter:** What bounded throughput (CPU, I/O, lock, GC, network)?
  2. **Repeatability:** Warmup + ≥5 runs + p50/p95/p99 variance (same machine/load before & after).
  3. **Right Work:** Confirm compiler/cache didn't skip or dead-code-eliminate the work.
  4. **End-to-End Relevance:** Prove improvement at the real user/API boundary.

## Anti-Patterns
- Single-run timing, comparing cold vs warm caches, optimizing unprofiled cold paths.

## Verification & Stop When
Before/after A/B measurements under identical conditions confirm real improvement with zero correctness regressions.
