# standards-change-review: acceptance journeys (feature, v1)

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

## Verification

The journeys above are the acceptance tests, in `scripts/tests/test_change_review.py`.

| Requirements | Method | Proof |
|---|---|---|
| `STC-001`, `STC-012` | test | C1, C4 |
| `STC-004` | test | C1, C3 |
| `STC-005` | test | C1, C3 |
| `STC-014` | test | C3 |
| `STC-007`, `STC-008`, `STC-011` | test | C1, C2 |
| `STC-009`, `STC-010` | test | C1, C2 |
| `STC-002`, `STC-003`, `STC-006` | test | C2, C4 |
| `STC-015` | test | measured once with 2,000 changed files, result in the development note |
| `STC-013` | inspection | review of the verification standard |
