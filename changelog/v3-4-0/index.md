# v3.4.0

> Minor release: a repository chooses how strictly its code is modularized.


Minor release: a repository chooses how strictly its code is modularized. A
repository that sets nothing keeps its rules.

## Added

- Modularization levels: a repository sets `architecture.modularization` in
  `standards.toml` to `none`, `minimal` (the default, the rules that applied
  before), or `advanced`, a module tree (`ARC-072` to `ARC-078`). Nothing
  changes for a repository that sets nothing. Roadmap: RM-8.
  Spec: standards@v3, standards-architecture@v4, standards-modularity@v1.
- With `advanced`, `check` and `sync --check` validate the module map
  `modules.toml`: paths, public APIs, visibility, and cycles between modules.
  The repository's own tool checks the code (`boundary_check`).
- `docs/guides/modularization-trial.md`: how another repository measures
  whether a module tree helps its agents.

## Changed

- The source of `scripts/standards.py` is a module tree in
  `src/standards_tool/`, joined by `scripts/build-standards.py`. Consumers
  still receive one file with the same behavior.

## Fixed

- `check-specs` names the complete fix again when a specification directory
  or file is a symlink (`SEC-007`).


[GitHub release v3.4.0](https://github.com/projectious-work/standards/releases/tag/v3.4.0)


---
Source: https://projectious-work.github.io/standards/changelog/v3-4-0/index.md
