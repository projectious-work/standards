# standards-modularity: requirements (feature, v1)

Normative, *EARS* style. IDs `STM-NNN` are unique in this slug, never reused. Basis:
`standards-architecture@v4` (`STA-NNN`). Terms of the basis apply. Additional terms: **level** = the
value of `architecture.modularization` in `standards.toml`; **map** = `modules.toml` in the
repository root; **module** = one `[[module]]` entry of the map; **parent** of module `a/b/c` = the
module `a/b`; **siblings** = modules with the same parent, or both without one; **finding** = one line
`error: <cause>; fix: <action>` on stdout, exit 1. `interfaces.toml` holds the keys and every message;
this file cites their `id`s.

## Level

- **STM-001** `standards/schemas/repository-settings-v1.schema.json` SHALL accept an optional table
  `[architecture]` with the optional key `modularization`, one of `none`, `minimal`, `advanced`, with
  default `minimal`. Any other key or value SHALL be a finding of the settings check.
- **STM-002** If the level is absent, `none`, or `minimal`, the tool SHALL NOT read the map.

## Map

- **STM-003** If the level is `advanced` and the map does not exist, the tool SHALL report
  `map.missing`.
- **STM-004** The map SHALL have the keys of `format.module-map`. If it is not UTF-8, not TOML, or
  violates the schema `$defs.module_map` of the settings schema, the tool SHALL report the cause with
  the key path and check nothing more of it.
- **STM-005** If an `id` is declared twice, the tool SHALL report `module.twice`.
- **STM-006** If the parent of a module is not declared, the tool SHALL report `module.parent`.
- **STM-007** If the `path` of a module does not exist or resolves outside the repository, the tool
  SHALL report `path.absent` or `path.outside`.
- **STM-008** If the `path` of a module is not below the `path` of its declared parent, the tool SHALL
  report `path.not-in-parent`. If the paths of two siblings are equal or one contains the other, it
  SHALL report `path.overlap` once, for the module declared later.
- **STM-009** Each entry of `api` SHALL exist and be the `path` of the module or lie below it;
  otherwise the tool SHALL report `api.absent` or `api.not-in-module`.

## Dependencies

- **STM-010** A module MAY use its siblings and the siblings of each of its ancestors. The map SHALL
  NOT list the use of a module's own submodules, which is always allowed. Any other entry of `uses`
  SHALL be reported: an undeclared `id` as `uses.unknown`; the module itself, its ancestor, or its
  descendant as `uses.own-tree`; every other module as `uses.private`, naming the ancestor of the used
  module that is visible.
- **STM-011** For each level of the tree, a use of `t` by module `m` SHALL count as a dependency of
  the sibling of `t` that is `m` or contains `m`. If these dependencies form a cycle, the tool SHALL
  report `uses.cycle` with one cycle per level of one parent.
- **STM-012** A repository MAY stop its map at any depth. The tool SHALL NOT report files or
  directories that no module covers.
- **STM-013** The tool SHALL NOT run `boundary_check` and SHALL NOT read the content of any `path` or
  `api`.

## Rules in the standards

- **STM-014** `software-architecture-and-code-design.md` SHALL define the three levels, which rules
  each applies, the rules of the module tree, when to stop splitting, the map, and how agents use it.
  `application-profiles.md` SHALL list the table `[architecture]`.
- **STM-015** The standard SHALL say that `boundary_check` runs in the local fast gate, and SHALL state
  the measured cost of `advanced` as information for the choice.

## This repository

- **STM-016** This repository SHALL use the level `advanced`, with the packages of
  `src/standards_tool/` as modules and `python3 scripts/build-standards.py --check` as its
  `boundary_check`. The build SHALL exit 1 when the `uses` of a package in the map differ from the
  packages it imports.
- **STM-017** The repository SHALL hold a trial guide, `docs/guides/modularization-trial.md`, with which
  another repository compares agents' work with and without a module tree: task choice, hidden tests,
  isolated copies, measures, and a result table.

## Compatibility

- **STM-018** A repository whose `standards.toml` has no `[architecture]` table SHALL get the same
  result from `check` as from release v3.3.0, apart from the version and changed standards text.

## Security and data

- **Surfaces and trust boundaries:** one new untrusted input, the map of the repository under check.
  It is parsed as TOML and validated; its strings are compared and printed, never run.
- **STRIDE:** spoofing: no identity is involved. Tampering: the map is a reviewed file in git.
  Repudiation: git history. Information disclosure: a path that leaves the repository is refused
  (`STM-007`), and no file content is read (`STM-013`). Denial of service: the work grows with the
  number of modules times their uses; git limits apply as before. Elevation of privilege:
  `boundary_check` is a string for people and agents, not run by the tool (`STM-013`).
- **Data:** module names and paths; the class of the repository. Nothing is stored or sent.
- **Secrets, authentication, authorization, cryptography:** none.
