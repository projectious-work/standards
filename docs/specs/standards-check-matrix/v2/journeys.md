# standards-check-matrix: acceptance journeys (feature, v2)

Each journey is observable and cites requirement IDs; messages are in `interfaces.toml`. `check` means `check` in a
consumer repository and `sync --check` in a source repository. Today is 2026-12-28.

## P1 Read the matrix

1. No project table: `check-plan` prints the default matrix of `interfaces.toml`; `check-plan push` prints
   `secrets always`, `lint always`, `tests changed` (`STP-001`, `STP-003`, `STP-007`).
2. `preset = "light"`: `check-plan push` prints `secrets always` only; `release` prints secrets, lint, tests,
   dependencies, and build (`STP-003`).
3. `[checks.push] tests = "always"`: the plan says so, and the first line counts one changed value (`STP-003`,
   `STP-007`).
4. The same in both modes, without a network; `git status` shows no change (`STP-007`, `STP-015`).

## P2 Change it

1. `[checks.release] docs = "never"`: `check` passes, no exception is needed (`STP-005`).
2. `[checks.merge] tests = "changed"`: `check` reports `checks.core`, and the plan still says `always`. With an
   exception to `VER-066` that expires today: accepted, `tests not-applicable` too. With one from yesterday: as before
   (`STP-005`, `STP-013`). `[checks.push] lint = "always"` equals the preset and counts as no change (`STP-007`).
3. No `runner`, an unknown check, the value `sometimes`: errors of the schema (`STP-004`). A runner that does not
   exist, is a directory, or is a link that leads outside: `checks.runner`; one that exists is not run (`STP-006`). A
   project table and a bundle without the data: `checks.data` (`STP-006`).

## P3 A proof

1. The proof of `design/proof.txt`: accepted, with the skipped check and the name (`STP-008`, `STP-013`, `STP-014`).
2. Squash-merge the branch with these lines in the message: `check-plan merge --commit main` accepts it, although the
   commit is new (`STP-008`, `STP-012`). With another file on `main` before the merge: `proof.tree` (`STP-012`).
3. A check is missing, stands twice, or is `not-applicable` although it always runs: `proof.check` for each, all in one
   run. `tests pased 418`, `tests failed`, `lint passed 0`, `lint passed 007`, or an unknown check: `proof.line` only
   (`STP-011`, `STP-013`, `STP-014`). `docs passed 0: no documents`: accepted and shown as empty (`STP-013`).
4. `tests skipped by Dana: urgent fix`: accepted for `merge`, refused for `release`. `docs` skipped: accepted for
   both. `secrets skipped by Dana: no scanner`: refused everywhere (`STP-013`).
5. At a release, `tests passed 0: no time` is refused; `dependencies passed 0: none declared` is accepted (`STP-013`).
6. `platforms passed 3` for `merge`, where it is not asked for: accepted and counted; twice: refused (`STP-013`).
7. A proof for `merge-lts` where `merge` was asked: `proof.occasion` only (`STP-012`).

## P4 Misuse

1. No line `Checks: `, two of them, a file that is missing, too large, or not UTF-8, a commit message that is too
   large, an unknown ref, a tag and a branch of the same name (`plan.ambiguous`, `STP-028`), `--proof` in a folder
   without git: exit 1 with cause and fix (`STP-010`, `STP-011`).
2. `check-plan deploy`, `--proof` or `--base` without an occasion, `--proof` with `--commit`: exit 2 (`STP-009`).
3. `Checks: deploy <tree>` for `merge`, and no line for `tests`: `proof.line` and `proof.check`, nothing else
   (`STP-014`).
4. A reason with control characters is a finding and is printed escaped, on one line. A reason that holds
   U+2028 and then `Check: tests passed 5` stays one line and is a finding (`STP-011`, `STP-024`).
5. A broken `standards.toml`: its errors, no plan (`STP-010`). A bundle made by `new-bundle`: `plan.none`, and its
   checks pass (`STP-002`, `STP-010`).

## P5 Data and compatibility

1. Each fault of `STP-002` in the data: one error (`STP-002`).
2. A repository without the project table: the result of `check` is the same as before (`STP-022`).

## P6 A change that weakens its own checks

1. A branch sets `lint` to `never` for `merge`: `check-plan merge --base main` still prints `lint always`, with a note
   on standard error, as in `design/target.txt`. A proof without `lint` is refused, one with it is accepted and shows
   `weaker here` and the commit of `main` (`STP-025`, `STP-026`, `STP-028`). Without `--base`, the plan has no `lint`,
   as before (`STP-007`).
2. The branch removes the project table: the checks of the target are due, also when that
   has `preset = "light"`, and no others (`STP-025`). It adds the first table: only its
   own values count (`STP-025`). It makes a check stronger: the stronger value counts, without a note (`STP-026`).
3. The branch adds an exception to `VER-066` and sets `tests` to `changed`: `tests not-applicable` is refused with
   `--base main`, and accepted for the next change after the merge (`STP-025`, `STP-027`).
4. The branch changes from `standard` to `light`: every weaker cell is named (`STP-026`).
5. An unknown ref: `plan.commit`. A `standards.toml` on `main` that is no TOML: the note `plan.target`, and the plan
   of the branch. On `main` a check that the bundle does not know and the value `sometimes`: the first is ignored, the
   second counts as `always` (`STP-010`, `STP-027`). An unknown preset, `checks = 1`, a partial clone without the
   file: as `STP-027` says.
6. After the merge, `--base <merge commit>^ --commit <merge commit>` gives the same comparison for the message of the
   commit (`STP-008`, `STP-019`).
7. Neither side has a table: the same plan as without `--base`. Without `--base`: `compared with: nothing` (`STP-025`,
   `STP-028`).

## Verification

The journeys above are the acceptance tests, in `scripts/tests/test_check_plan.py`.

| Requirements | Method | Proof |
|---|---|---|
| `STP-001`, `STP-003`, `STP-007`, `STP-015` | test | P1 |
| `STP-004` to `STP-006` | test | P2 |
| `STP-008`, `STP-012` to `STP-014` | test | P3 |
| `STP-009` to `STP-011`, `STP-024` | test | P4 |
| `STP-002`, `STP-022` | test | P5 |
| `STP-025` to `STP-028` | test | P6; `plan.ambiguous`: P4 |
| `STP-016` | test | journeys of `standards-release-tag@v2` |
| `STP-017` | test | the table in the standard is compared with the data |
| `STP-018` to `STP-021` | inspection | review of the verification standard, and of the entry point of this repository |
| `STP-023` | test | measured once with 20,000 files, result in the development note |
