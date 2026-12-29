# RM-68 Bottlenecks are found with the profiler of the language

## 2026-12-28 Skill and profilers

- **Origin:** `docs/ideas/2026-12-27-profiling-skill.md`.
- **Scope:** the section `Finding bottlenecks` in the architecture standard (`ARC-082` to
  `ARC-090`), the generated skill `s-profiling`, and a section `Profiling` in the guides
  for Python, TypeScript, Go, Rust, Zig, C, and SQL.
- **Own skill, no own standard:** the architecture standard already owns the performance
  rules (`ARC-066` to `ARC-068`). The tools stand in the guides, so a repository loads
  only those of its languages and can choose others (`LNG-008`).
- **Tried on small programs with a planted bottleneck** (Linux, 4 virtual cores, as root):

  | Tool | Result |
  |---|---|
  | py-spy 0.4.4 | found it; without `--idle` it left out 1.5 seconds of waiting |
  | `profiling.sampling`, Python 3.15.0b4 | found it, waiting included |
  | `node --cpu-prof`, `--heap-prof`, Node.js 22 | right line, but under the name of the caller, because V8 had merged the function; waiting is `(idle)` |
  | `go test` with `pprof`, Go 1.27 | found it, time and memory; the block and mutex profiles were written, not read |
  | perf 6.8 | found it in C, Rust, and Zig; the virtual machine has no hardware counters, so perf samples by time |
  | samply 0.13.1 | on Linux it refused to run until `perf_event_paranoid` was 1; perf ran without that, so it is the choice there |
  | Callgrind | found it in C; stopped at an unknown instruction in Zig until the build had `-mcpu=baseline` |
  | criterion 0.8.2, DHAT, `tracemalloc` | ran and gave plausible values |
  | `EXPLAIN (ANALYZE, BUFFERS)`, PostgreSQL 16 | showed the full scan; 17 ms before the index, 0.1 ms after |

- **Trial with an agent (Opus 5.6), one run each:** a slow report in Python with 78 %
  waiting, 21 % scans without an index, and one ugly but harmless function. Both agents
  found both causes and left the harmless function alone: 5.0 to 0.26 seconds with the
  skill, 5.0 to 0.24 without, in 117 and 65 seconds of work. The skill gave no better
  result here. Its report also had a target, the spread, and the gain of each change.
- **Changed after the trial:** the agent with the skill rebuilt the input data by mistake,
  so `ARC-085` now asks for a copy of the data and the kept output. `ARC-089` says when a
  kept value counts as a cache, and `ARC-084` when to propose a target. The trial was not
  repeated.
- **Skill choice:** a sub-agent that saw only the descriptions (Opus 5.6) chose the
  expected skill in 70 of 70 sample tasks, two of them new.
- **Always-on text:** 1,087 of 1,100 words. The descriptions of twelve skills became shorter to make
  room.
- **Removed test:** `test_sau_014_current_skills_equal_the_v3_files_when_unchanged` compared
  skills unchanged since v3.0.0. The last one was `s-language-guides`, which changes here; the
  test itself asks to be removed then. The other test of `SAU-014` stays.
- **Version:** a minor release is enough. The rules bind only someone who looks for a
  bottleneck.
- **Not tried:** macOS, Windows, the panels of the browser, a large code base, and whether
  the skill helps in harder cases (`ABL-056`). Assembly and C++ have no guide yet (RM-69);
  perf and Callgrind also read such programs.

## 2026-12-29 Released in v5.3.0

- **Roadmap item:** RM-68, released in v5.3.0 (release commit d259a56).
- **Checks on the release content:** 885 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.2.0, v5.0.0, v5.1.0,
  and v5.2.0. The published tag was cloned, installed in an empty repository, and checked.
