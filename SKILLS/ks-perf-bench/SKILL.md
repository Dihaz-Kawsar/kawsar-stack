---
id: ks-perf-bench
name: Profile-First Performance & Benchmark Vetting
tier: core
description: Profiler-backed bottleneck isolation, anti-DCE repeatable benchmarking (p50/p95/p99), and identical-condition A/B verification.
triggers: [performance, perf, latency, profile, benchmark, throughput, memory, slow, optimize, flamegraph]
---

# Profile-First Performance & Benchmark Vetting

## When to Use
Investigating slow latency, high CPU/memory usage, database bottlenecks, or validating a performance optimization claim.

## Steps
1. **Reproduce & Profile Before Editing:**
   - Never guess the bottleneck or micro-optimize cold paths. Capture baseline profiler evidence (`cProfile`, `py-spy`, `pprof`, `node --cpu-prof`, `perf`, or `EXPLAIN (ANALYZE, BUFFERS)`) and record exact hotspot `file:line`.
2. **Vet the Benchmark (4 Mandatory Gates):**
   - **Limiter:** Confirm the benchmark stresses the real bottleneck (CPU, allocation, lock, I/O, or query plan), not startup or logging overhead.
   - **Repeatability:** Include warmup iterations plus >=5 timed runs; report `p50`, `p95`, and `p99` (never cherry-pick a single lucky run).
   - **Right Work (Anti-DCE):** Consume/hash/assert the computed result so the compiler or JIT cannot dead-code-eliminate the work.
   - **End-to-End Relevance:** Verify the optimized hot path moves the real public-entrypoint latency or memory metric.
3. **Algorithmic / Structural Fix First:**
   - Fix complexity, unnecessary allocations, N+1 queries, lock contention, or redundant serialization before low-level tweaks. Keep code readable and DRY.
4. **Identical-Condition A/B Verification & Gate:**
   - Re-run the exact baseline harness under identical inputs and environment; report a Before/After table (`p50`, `p95`, `p99`, peak memory, `% delta`).
   - Run full functional test suite (`> 0` tests) and `ks-run gate --double-confirm`.

## Stop When
Pre-edit profiler hotspot, all 4 benchmark vetting gates, Before/After A/B table, passing tests (`> 0`), and `ks-run gate --double-confirm` all pass.
