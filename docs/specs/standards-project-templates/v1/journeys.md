# standards-project-templates: acceptance journeys (feature, v1)

Each journey is observable and cites requirement IDs; messages are in `interfaces.toml`.

## P1 A new project

1. From a release checkout: `new-project ../billing-api --language python` creates the files, installs the standards, and
   prints the next steps with `uv sync --locked` (`SPT-001`, `SPT-004`, `SPT-008`). The name comes from the folder
   (`SPT-002`).
2. No path and no content of the project contains `starter`; the template is unchanged (`SPT-004`, `SPT-016`).
3. In a folder that holds `.git` and `LICENSE`: both stay as they are (`SPT-003`).
4. For `go` with `--module example.org/team/billing`: `go.mod` and all imports use it (`SPT-002`, `SPT-004`).
5. For `zig` with the names `billing` and `billing-api`: the compiler accepts both fingerprints (`SPT-005`).
6. Twice into different folders with the same name: equal files (`SPT-007`). With the network disabled: the same
   (`SPT-007`).

## P2 Refusals

1. A folder with one file, a symlink, a file, a folder inside the standards repository, a missing parent folder, and
   the names `Billing`, `a`, `x--y`, one of 31 characters, and `import` for `python`: exit 1, nothing written (`SPT-002`,
   `SPT-003`, `SPT-006`).
2. A full folder and a reserved name in one call: both findings (`SPT-006`).
3. A checkout that is no release: exit 1 as for `install`, nothing written; with `--allow-unreleased`: exit 0
   (`SPT-006`).
4. A folder that becomes read-only while the files are written: exit 1, and nothing that the command created is left
   (`SPT-006`).
5. An unknown language: `project.language`. No `<dir>`, no `--language`, two folders, `--name` twice, `--module` for
   `python`, and the command in consumer mode: exit 2 (`SPT-001`).

## P3 The templates

1. `check-templates.py` passes for all eight, each with the planted fault found (`SPT-013`, `SPT-014`, `SPT-015`).
2. With one program missing: that language is not checked, the others are, exit 1. `check-templates.py cobol`: exit 2
   (`SPT-015`).
3. The gate, started from another folder, checks the project (`SPT-014`).
4. The example of each language: due tasks, oldest first; a time without zone, an empty title, an unknown field, a
   missing file, and no file at all (`SPT-010`, `SPT-011`). The page for `web`: four runs of the browser test
   (`SPT-011`).
5. A template without `gate` in its manifest, or with a word `starter` that stays: the unit tests fail (`SPT-016`).

## P4 The choice of libraries

1. `[libraries.python]` with `dates = "whenever"`: `check` passes, and neither `AGENTS.md` nor a skill names it
   (`SPT-018`).
2. `date = "whenever"`, `[libraries.cobol]`, `[libraries.web]`, an empty value, and one with a line break: `check` fails
   and names the key (`SPT-018`).
3. A repository without the table: the result is the same as before (`SPT-018`).

## Verification

The journeys above are the acceptance tests: P1, P2, and P4 in `scripts/tests/test_new_project.py`, P3 in
`scripts/check-templates.py` and the tests of each template.

| Requirements | Method | Proof |
|---|---|---|
| `SPT-001` to `SPT-004`, `SPT-006` to `SPT-008` | test | P1, P2 |
| `SPT-005` | test | P1 with the compiler, in the trial of `zig` |
| `SPT-009`, `SPT-016` | test | P3, unit tests |
| `SPT-010`, `SPT-011`, `SPT-013` to `SPT-015` | test | P3 |
| `SPT-012`, `SPT-020` | test | unit tests of the required files |
| `SPT-018` | test | P4 |
| `SPT-017`, `SPT-019`, `SPT-021` to `SPT-023` | inspection | review of the guides and the rules |
| `SPT-024` | test | measured once per language, result in the development note |
