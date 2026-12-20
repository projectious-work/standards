# standards-modularity: overview (feature, v1)

Non-normative. Basis: `standards-architecture@v4`. Roadmap item RM-8; idea
`docs/ideas/2026-12-19-module-tree-for-agents.md`.

## Approach

A repository chooses a level with one key. Only `advanced` adds a file, `modules.toml`: the module
tree with each module's hidden decision, public API, and dependencies. The tool checks that the
declared tree keeps its own rules. Whether the code keeps to the tree is checked by the language's
tool, for example import-linter, dependency-cruiser, or Go `internal/` directories, through the
command that the map names.

## Decisions

- **One key, no query command.** The level needs no layered settings (RM-7), so RM-8 no longer
  depends on it.
- **The map is a working file, not part of a frozen specification.** It changes with the code in the
  same pull request. The architecture specification names the top-level modules.
- **The map's schema sits in the settings schema** (`$defs.module_map`), because every bundle,
  including one made by `new-bundle`, already holds that file.
- **One level per repository.** Mixed levels can be added when a repository needs them.
- **`none` drops the modularization rules only.** Error handling, security, comments, and tests stay.
- **Uncovered files are no finding.** A large codebase can adopt the tree one part at a time.

## Evidence for the choice of level

The pilot on this repository's tool (16 runs of one model, four tasks, 3,577 lines) found no
difference in correctness. The module tree used 7% more tokens overall, and 20% more on the task that
crossed seven modules. It exposed one hidden defect. Larger codebases, harder tasks, and parallel
agents are untested; the trial guide (`STM-017`) lets other repositories test them.

## Trace: architecture requirements to feature requirements

| STA | STM |
|---|---|
| `STA-054`, `STA-055`, `STA-056` | `STM-016` |
| `STA-057` | `STM-002` to `STM-013` |
| `STA-040`, `STA-046` | messages in `interfaces.toml` |
| `STA-050`, `STA-051`, `STA-053` | `STM-007`, `STM-013` |
| `STS-039`, `STS-040` (concept) | `STM-001`, `STM-003`, `STM-014`, `STM-015`, `STM-018` |
