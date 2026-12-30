# standards-change-review: acceptance journeys (feature, v2)

Each journey is observable and cites requirement IDs; messages are in `interfaces.toml`.

## C1 A complete review

1. On a branch with an added, a modified, and a deleted file: `change-review --base main` prints a record with three
   open entries, sorted, and both commits (`STC-001`, `STC-004`). It is valid TOML (`STC-005`).
2. Check the empty record: exit 1, one line per file (`STC-008`, `STC-011`).
3. Mark two files as reviewed and skip one with a reason: exit 0; the summary names the counts and the reason
   (`STC-011`).
4. Add an open finding in a file that the change does not touch, an accepted one, a question, and a behavior: exit 0,
   and the summary shows each with its text (`STC-009`, `STC-010`).
5. The same in a consumer repository, with the network disabled; `git status` shows no change (`STC-001`, `STC-012`).

## C2 Gaps

1. Delete an entry, list one twice, add a file that did not change, name a wrong kind of change, skip without a
   reason: each is a finding, all in one run, also when another entry has a wrong form or an unknown key (`STC-008`,
   `STC-011`). Skip every file: exit 1 (`STC-008`).
2. Commit once more and check the old record: `record.commit` (`STC-007`).
3. A finding without a case, with the severity `urgent`, `refuted` without a reason, or in a file that does not exist:
   exit 1 (`STC-006`, `STC-009`). A behavior whose `intended` is a text: exit 1 (`STC-006`, `STC-010`).

## C3 The list

1. `main` has moved on since the branch began: its files are not in the list (`STC-004`).
2. A renamed file, also with `diff.renames` switched on in git: one deleted and one added. A file that becomes a link
   is `type changed`; a new submodule is one entry; `git replace` of head or of the tag in `--base`, and a graft,
   change nothing (`STC-004`).
3. Paths with spaces, quotes, umlauts, a backslash, a line break, a carriage return, both, bytes that are not UTF-8,
   and one that begins with `bytes:`: none is missing, the record is valid TOML and passes when filled in. Renaming
   the one that is not UTF-8 gives two entries (`STC-005`). A reason with control characters is printed escaped, on
   one line (`STC-014`).
4. `--base` names the last reviewed commit: only what changed since is in the list (`STC-004`).

## C4 Misuse

1. No `--base`, `--base` twice, `--all`, an operand: exit 2 (`STC-001`).
2. An unknown ref, a ref that starts with `--`, unrelated histories, no git repository, a tag and a branch of the same
   name, also with `~0` behind it: exit 1 with cause and fix, nothing on standard output (`STC-002`, `STC-012`).
3. `--base HEAD`: `change.empty`, also with `--check` (`STC-003`). A partial clone without the files: `git.objects`,
   and no connection (`STC-002`, `STC-012`).
4. A record that is missing, too large, no TOML, or has an unknown key: exit 1 (`STC-006`).

## C5 A touched test or check

1. For each language of `STC-018`, a branch with one planted case of each kind that applies: the empty record holds a
   place with file, kind, and detail (`STC-016`, `STC-018`, `STC-020`, `STC-023`).
2. Fill in the files only: exit 1, one line for each place. Mark one place as `harmless` with a reason and one as
   `approved` with a reason and a name: exit 0, and the summary shows both with file, kind, and reason (`STC-021`,
   `STC-011`). `approved` without a name, `harmless` without a reason, a changed detail, an entry twice, and one for a
   place that is not there: exit 1, all in one run (`STC-021`).
3. `lint = "never"` in `standards.toml`, `|| true` in the file that `checks.runner` names, a higher limit in the
   settings of Ruff, the first `[tool.ruff]` in `pyproject.toml`, a test of `pytest` whose result is compared with
   itself: a place each (`STC-016`). A helper `scripts/check.sh` beside the entry point `scripts/check`: a place as
   well.
4. A test file over 1,000,000 bytes, and one that is not UTF-8: `not read` (`STC-016`). A source file over the limit:
   `not read` too. A Python file that does not parse: its tests are still compared (`STC-017`).
5. A test moves from `tests/` to a folder that is none for tests: `test removed`. One skip mark moves from one test to
   another: a place for the second (`STC-016`, `STC-017`). An `assert` moves into an `if` above it, in Python:
   `test changed` (`STC-017`). Two tests of the same name, eleven removed tests, a name of 150 characters, a changed
   link, a changed value at character 1,500 of a line, a `pyproject.toml` that does not parse: as `STC-020` and
   `STC-024` say. A one-line test that gets another name and another content, and a decorator with fewer cases: a
   place (`STC-017`). In Rust, a helper function without `#[test]`: no place.

## C6 No place

1. A new test, a test that moved to another changed file, one with a new name and the same content, and one that is
   only indented as a whole, a moved test that was skipped before, a moved test with a decorator over several lines,
   and a new test behind the last one of a block: no place, in each language with named tests (`STC-017`, `STC-023`).
2. A new version of the project in `pyproject.toml`, a new version of an action in a workflow: no place (`STC-017`).

## C7 The data

1. An invalid pattern, a missing language, and one that the settings schema does not know: `sync --check` exits 1 with
   `lint.safeguards` for each (`STC-019`). A bundle made by `new-bundle`: its checks pass, and the command says on
   standard error, in the record, and in the summary that places are not looked for (`STC-019`).
2. A file with one line of 1,000,000 characters that nearly fits a pattern, for each language: under 2 seconds
   (`STC-014`). A test name with control characters is printed escaped, on one line (`STC-020`).

## Verification

The journeys above are the acceptance tests, in `scripts/tests/test_change_review.py`, C5 to C7 in
`scripts/tests/test_safeguards.py`.

| Requirements | Method | Proof |
|---|---|---|
| `STC-001`, `STC-012` | test | C1, C4 |
| `STC-004` | test | C1, C3 |
| `STC-005` | test | C1, C3 |
| `STC-014` | test | C3, C7 |
| `STC-016`, `STC-018`, `STC-020`, `STC-021`, `STC-024` | test | C5 |
| `STC-017`, `STC-023` | test | C5, C6 |
| `STC-019` | test | C7 |
| `STC-007`, `STC-008`, `STC-011` | test | C1, C2 |
| `STC-009`, `STC-010` | test | C1, C2 |
| `STC-002`, `STC-003`, `STC-006` | test | C2, C4 |
| `STC-015` | test | measured once with 2,000 changed files, result in the development note |
| `STC-013`, `STC-022` | inspection | review of the verification standard, the Git standard, and the module guide |
