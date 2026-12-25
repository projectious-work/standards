# RM-47 Contracts that a person can read and approve quickly

## 2026-12-25 Implementation

- **Scope:** the checks of the readable parts in `src/standards_tool/specs/`, the command
  `spec-page` in the module `src/standards_tool/review/`, `SPL-052` to `SPL-064`,
  `SDD-051` to `SDD-055`, and the views `flow` and `network` in `ARC-052`.
- **Specifications:** `standards@v8`, `standards-architecture@v9`,
  `standards-contract-review@v1`.
- **Own Markdown reader:** the tool uses only the standard library and shows a subset.
  Everything outside it, such as HTML, appears as text.
- **Catalog values:** the page shows each value as the file writes it, so the tool cuts it
  out of the TOML or JSON text. A test compares every value of all catalogs in this
  repository with the result of the TOML parser.
- **Findings of `check-specs` in the page command:** they go to stdout, as everywhere in the
  tool. With `> review.html` the file then holds the error, and the exit code is 1.
- **Large texts:** above 4,000,000 word pairs the page marks a whole requirement as changed
  instead of comparing words.
- **Tests:** `scripts/tests/test_review.py`.

## 2026-12-25 Open: trial with two people

`STV-048` asks for a trial before the first release with this feature: two people who do not
know a contract say after three minutes with its page what it is about, what changes, and what
is to be approved. The result goes here.
