# standards-modularity: acceptance journeys (feature, v1)

Each journey is observable and cites requirement IDs; messages are in `interfaces.toml`. `check` means
`check` in a consumer repository and `sync --check` in a source repository.

## M1 Level

1. No `[architecture]` table and a broken `modules.toml`: `check` exits 0 (`STM-002`, `STM-018`).
2. `modularization = "none"`, then `"minimal"`: the same (`STM-002`).
3. `modularization = "strict"`: exit 1, the message names `architecture.modularization` (`STM-001`).
4. `modularization = "advanced"` without a map: exit 1 `map.missing` (`STM-003`).

## M2 Valid map

1. The example of `format.module-map` with its files: exit 0 (`STM-004`, `STM-010`).
2. Extra source files that no module covers: exit 0 (`STM-012`).
3. `boundary_check = "touch ran"`: exit 0, and no file `ran` exists (`STM-013`).

## M3 Broken tree

Each change of the example gives exit 1 and the named message:

1. Syntax error: `map.syntax`; no `owns`, an unknown key, or `path = "../x"`: `map.schema` (`STM-004`).
2. A second `foundation`: `module.twice` (`STM-005`).
3. No entry `billing`: `module.parent` (`STM-006`).
4. A path that does not exist: `path.absent`; a symlink that leaves the repository: `path.outside`
   (`STM-007`).
5. `billing/tax` at `src/tax`: `path.not-in-parent`; two siblings at one path: `path.overlap`
   (`STM-008`).
6. An absent API file: `api.absent`; an API file of another module: `api.not-in-module` (`STM-009`).

## M4 Dependencies

1. `billing/tax` uses `foundation`, a sibling of its ancestor: exit 0 (`STM-010`).
2. `foundation` uses `billing/tax`: `uses.private`, naming `billing` (`STM-010`).
3. `billing/tax` uses `billing`, or `billing` uses `billing/tax`: `uses.own-tree` (`STM-010`).
4. An unknown module: `uses.unknown` (`STM-010`).
5. `foundation` uses `billing`: `uses.cycle` with `billing -> foundation -> billing`. The same when
   only `billing/tax` uses `foundation` (`STM-011`).

## M5 This repository

1. `sync --check` and `build-standards.py --check`: exit 0 (`STM-016`).
2. Remove a package from a `uses` list of `modules.toml`: the build exits 1 (`STM-016`).
3. A reader finds the levels and the tree rules in the architecture standard, the settings table in
   the profiles standard, and the trial guide (`STM-014`, `STM-015`, `STM-017`).
