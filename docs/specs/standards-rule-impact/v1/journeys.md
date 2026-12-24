# standards-rule-impact: acceptance journeys (feature, v1)

Each journey is observable and cites requirement IDs; messages are in `interfaces.toml`.

## I1 Ask before a change

1. `impact` with a rule that another rule cites: the other rule appears once with its line, and the skills
   of the standard are named (`STI-005`, `STI-006`).
2. A table outside every rule cites it: the line appears in the group `standards` (`STI-007`).
3. A range that includes the rule appears; a range that ends before it does not (`STI-006`, `STI-007`).
4. `--json` holds the same facts (`STI-001`).

## I2 Own files

1. A new file, not committed, cites the rule: it appears with its line (`STI-009`).
2. A file ignored by git, a link, a binary file, and a generated skill cite it: none appears (`STI-009`).
3. Two versions of a specification cite it: the newest is listed, the other is counted (`STI-008`).
4. The same in a consumer repository; the files of `.standards/` appear as standards only (`STI-001`).

## I3 Edge cases

1. A rule without citations: every group shows 0, the number of files is above 0, exit 0 (`STI-004`,
   `STI-010`).
2. A retired rule: `retired` and the line of its entry (`STI-005`).
3. An unknown ID: exit 1 `rule.unknown` (`STI-002`). No ID, two IDs, `--all`, `--json` twice: exit 2
   (`STI-003`).
4. Outside a git repository: exit 1 `repo.git` (`STI-012`).
5. Two runs print the same bytes, and `git status` shows no change (`STI-001`, `STI-011`).
