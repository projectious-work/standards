# standards-adherence: acceptance journeys (feature, v1)

Each journey is observable and cites requirement IDs; messages are in `interfaces.toml`. Today is 2026-12-28.

## H1 Switch recording on

1. No table `[adherence]`, or `record = false`: `sync` writes the same bytes as before (`STH-001`, `STH-002`).
2. `record = true`: the `AGENTS.md` block ends with the text of `request`, once; no skill changes; a second `sync` changes
   nothing, and `check` passes. With a bundle that has no file `request`, nothing changes. With one whose text is
   empty, has two lines, or holds `<!--`, the lint of the bundle reports `lint.adherence` (`STH-002`).
3. `record = "yes"`, or an unknown key: errors of the schema (`STH-001`).

## H2 Read the report

1. A history with the lines of `design/message.txt` and others gives a report like `design/report.txt` with the right
   counts (`STH-009`, `STH-010`).
2. The same line twice in one message counts once. A skill that is used and missed in one change counts as used. A skill
   that is missed as `overlooked` and `direct` in one change counts once, as `direct`. A skill of the project itself is
   listed (`STH-010`).
3. `--since <tag>`: only later changes. Commits of a branch that was merged without squash are not counted, only the merge
   commit (`STH-008`).
4. A proof with `Check: docs skipped by Dana: urgent`: the check is counted, and neither the name nor the reason is
   printed (`STH-009`, `STH-015`).
5. Exceptions that end today, tomorrow, and yesterday: `0 days left`, `1 day left`, `expired` (`STH-009`).
6. A history without records: the number of changes, exceptions if there are any, and the last line; no list of unused
   skills; exit 0 (`STH-009`, `STH-012`).
7. The same call twice, in both modes and without a network: the same output, and `git status` shows no change
   (`STH-008`, `STH-013`).

## H3 Odd lines and misuse

1. `Skill: s-security missed: no idea`, `Skill:  s-security`, `Finding: SEC-12 review`, `Finding: SEC-012 later on`: not
   counted, but reported with commit and line number, without their text; with five such lines, the number is five and
   three places are shown (`STH-011`, `STH-015`).
2. A line with control characters or 10,000 characters after `Skill: `: not readable, and nothing of it is printed. A ref
   with control characters: escaped in the message (`STH-015`).
3. A line that ends with a carriage return counts. U+2028 in a line does not end it (`STH-011`).
4. An unknown ref, an empty repository, a folder without git: exit 1 with cause and fix. `--since` twice or without a
   value, `--sinse`: exit 2 (`STH-012`).
5. A broken `standards.toml`: its errors, no report (`STH-012`). A repository without `standards.toml`: a report without
   exceptions (`STH-009`).
6. A shallow clone, and a history with 5,001 changes: the report says that changes are missing (`STH-008`).

## Verification

The journeys above are the acceptance tests, in `scripts/tests/test_adherence.py`.

| Requirements | Method | Proof |
|---|---|---|
| `STH-001`, `STH-002` | test | H1 |
| `STH-008` to `STH-010`, `STH-013` | test | H2 |
| `STH-011`, `STH-012`, `STH-015` | test | H3 |
| `STH-003` to `STH-007` | inspection | review of the standard on the use of agents |
| `STH-014` | test | measured once with 5,000 changes, result in the development note |
