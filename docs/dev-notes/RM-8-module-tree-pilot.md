# RM-8 Module tree pilot on the standards tool

## 2026-12-20 Protocol, fixed before the split

- **Roadmap item:** RM-8. Readers: the owner and maintainers of the tool.
- **Question:** do agents change `scripts/standards.py` with fewer tokens or
  fewer faults when its source is a checked module tree?
- **Conditions:** *before* is the single file at `main` 890bf2c; *after* is the
  same behaviour, with the source as a module tree and the single file built
  from it.
- **Tasks:** four changes, the same text in both conditions and without hints
  about structure: T1 roadmap dependency cycles (one place), T2 `--strict`
  for `sync --check` and `check` (crosses many parts), T3 link reference
  definitions (one lint, shared helpers), T4 `new-standard --dry-run`
  (scaffolding).
- **Runs:** two per task and condition, 16 in total, same model, each in its
  own clone.
- **Measures:** hidden command-line tests written before the split, the
  existing test suite, tokens, tool calls, and time.
- **Limits:** two runs per cell show only large effects; one model, one
  codebase of 3,577 lines, and tasks chosen by the same agent that splits.

## 2026-12-20 Results

- **Split:** 9 packages and an entry point, 265 top-level statements, three of
  them changed on purpose; the largest file has 246 lines. The shipped tool is
  still one file. All 283 existing tests pass.
- **Correctness:** no difference. All 16 runs passed every hidden test and
  broke no existing test, so the tasks were too easy to separate the two.
- **Tokens** (context at the end of a run, in thousands, runs 1 and 2):

  | Task | Single file | Module tree | Difference of means |
  |---|---|---|---|
  | T1 roadmap cycles | 46.8, 44.9 | 46.2, 46.8 | +1% |
  | T2 `--strict` | 60.4, 58.1 | 72.8, 69.2 | +20% |
  | T3 link definitions | 47.2, 46.1 | 50.6, 48.3 | +6% |
  | T4 `--dry-run` | 51.2, 54.8 | 49.4, 56.1 | -1% |
  | All | 409.5 | 439.4 | +7% |

  Tokens read from the cache over all turns: 3.23 million against 4.31
  million (+33%); T2 causes most of it, with 12 and 16 turns against 20 and 21.
- **Reading:** the tree did not help on local tasks, because agents search a
  single file and read only the hits. It cost more where a change crosses
  modules: T2 touched 7 source files instead of 1.
- **Found by the split:** `SYMLINK_FIX` was defined twice; the second value
  silently replaced the first, so `check-specs` prints an incomplete fix for
  symlinks. The build now rejects duplicate names.
- **Deviations:** the first three runs lacked the `spec/*` tags that one test
  needs; they were discarded and repeated in new clones. Time was not compared,
  because runs shared the machine.
- **Limits:** as in the protocol. The result does not speak for larger
  codebases, parallel agents, or harder tasks.

## 2026-12-20 Decision and implementation

- **Decision:** the owner merges the split and ships the level `advanced`, so
  that larger repositories can test it. The default stays `minimal`.
- **Scope:** `ARC-072` to `ARC-078`, the key `architecture.modularization`, and
  the check of `modules.toml`. Specifications: `standards@v3`,
  `standards-architecture@v4`, `standards-modularity@v1`.
- **Dependency dropped:** the level is one key, so RM-8 does not wait for the
  query command of RM-7.
- **Follow-up:** trials in larger repositories with
  `docs/guides/modularization-trial.md`; their results decide whether the
  advice in `ARC-072` changes.

## 2026-12-20 Released in v3.4.0

- **Roadmap item:** RM-8, released in v3.4.0 (release commit 0f6d3c8).
- **Tests:** at the release commit, `sync --check --release --base v3.3.0` and
  `build-standards.py --check` exit 0, `check-specs` ok, 304 unit tests OK.
  Trial upgrades from v2.3.0 and v3.3.0 passed `check`.
- **Consequences:** no migration; a repository that sets no level keeps its
  rules.
- **Follow-up:** aibox is asked to run the first trial in a large codebase.
