---
title: Bottlenecks are found with the profiler of the language
status: adopted
recorded: 2026-12-27
source: owner's request
roadmap: RM-68
---

## Problem or opportunity

The standards say when an optimization is allowed (`ARC-066`: only against a
measurement) and how a performance target is written (`ARC-068`). They do not say how a
bottleneck is found. No language guide names a profiler; only realtime simulations have
examples (`RTS`). An agent that is asked to make code faster therefore guesses, or picks
a tool that is no longer maintained.

## Proposal

A skill for the procedure, and one profiler per kind of measurement in each language guide.

The procedure: name the slow case and its target, build a repeatable load, measure a
baseline, profile, name the bottleneck with its share of the time, change one thing,
measure again, and record both numbers (`ARC-066`). It covers processor time, memory,
and waiting (input and output, locks), because a profile of processor time does not show
waiting. If no bottleneck stands out, the result says so and nothing is changed.

The guides name established tools only (`LNG-015`), one per job (`LNG-003`). First
candidates, to be tried before they become rules:

| Language | Candidates |
|---|---|
| Python | [`profiling.sampling`](https://docs.python.org/3.15/library/profiling.sampling.html) from Python 3.15, py-spy before that; `tracemalloc` for memory |
| TypeScript, JavaScript | Node.js `--cpu-prof` and `--heap-prof`; the performance panel of the browser |
| Go | `go test -bench` and `pprof`, both part of the toolchain |
| Rust | criterion for benchmarks; [samply or cargo-flamegraph](https://nnethercote.github.io/perf-book/profiling.html) |
| C, C++, Zig, assembly | `perf` on Linux, Callgrind for exact counts, Tracy for frames |
| SQL | the query plan of the database, for example `EXPLAIN ANALYZE` in PostgreSQL |

Clinic.js for Node.js is not a candidate: its README says that it is
[not actively maintained](https://awesome.ecosyste.ms/projects/github.com%2Fclinicjs%2Fnode-clinic).

A project can choose another profiler, as with every other tool of a guide (`LNG-008`).

## Decision

The owner asked on 2026-12-27 to put the idea on the roadmap. Scope and release are open.

## Open questions

- Own skill, or part of `s-language-guides` and `s-architecture`? `s-evidence` already
  names performance analysis, so the descriptions must be told apart.
- Which profilers work in a container without extra rights? Attaching to a running
  process and `perf` often need them.
- Does an agent find more real bottlenecks with the skill than without it? The
  measurement follows RM-64.
