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
