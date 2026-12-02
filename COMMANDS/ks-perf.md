---
id: ks-perf
name: ks-perf
command: /ks-perf
description: Profile-first latency, memory, DB query, and repeatable benchmark vetting workflow with identical-condition A/B verification.
args: "[--profile <cmd> | --memory | --db | --vet-bench <cmd>] [<target>]"
core:
  - CORE/KS-SYSTEM.md
skills:
  - SKILLS/ks-perf-bench/SKILL.md
packs:
  - PACKS/performance/SKILL.md
ks_agent: AGENTS/ks-refactor-perf.md
rules:
  - RULES/common.md
scripts:
  - SCRIPTS/filemap.py
  - SCRIPTS/lint_edit_check.py
  - SCRIPTS/submit_gate.py
auto_detect_stack: true
stack_inject:
  - rules
---

# /ks-perf

Isolate real performance bottlenecks with profiler evidence, fix algorithmically, and prove wins with vetted A/B benchmarks.

## Steps
1. **Profile baseline first (never guess hotspots):**
   - Run a real profiler (`cProfile`, `py-spy`, `pprof`, `node --cpu-prof`, `perf`, or `EXPLAIN (ANALYZE, BUFFERS)` for `--db`; if `--db` is set, also read `PACKS/databases/SKILL.md`).
   - Record exact hotspot `file:line` and baseline metrics (`measured`).
2. **Vet the benchmark (all 4 gates required):**
   - **Limiter:** Stresses the real bottleneck (CPU/alloc/lock/IO/query), not startup noise.
   - **Repeatability:** Warmup + >=5 runs reporting `p50`, `p95`, `p99`.
   - **Right Work (Anti-DCE):** Result consumed/asserted so compiler/JIT cannot optimize the work away.
   - **End-to-End Relevance:** Moves the real public-entrypoint latency or memory metric.
3. **Minimal algorithmic/structural optimization:**
   - State 4-line Pre-Edit Contract; fix algorithmic complexity, allocations, N+1 queries, or lock contention without obscuring clarity or duplicating helpers.
4. **Identical-condition A/B verification & completion gate:**
   - Run `ks-run lint --git-diff`, re-run the exact baseline benchmark under identical conditions, run full functional tests (`> 0` executed), and pass `ks-run gate --double-confirm` (Pass 1 -> 3-persona audit + `--check-cmd` -> Pass 2 `KS-GATE-PASS`).

## Output
- Profiler hotspot (`file:line`), 4-gate benchmark vetting check, Before/After A/B table (`p50`/`p95`/`p99`, delta), functional test proof, and `KS-GATE-PASS` stamp.

## Input
$ARGUMENTS
