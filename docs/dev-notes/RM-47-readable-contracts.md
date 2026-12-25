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
- **Large texts:** where the old and the new text have more than 100,000 pairs of equal
  words, the page marks the whole requirement as changed instead of comparing words.
- **Two versions of one slug on a page:** the contract gives an ID `<slug>.<ID>`, which would
  then stand twice. The second version gets `<slug>@v<N>.<ID>`.
- **Heading `In short`:** the requirement asks for it, the approved picture does not show it.
  The page has it for screen readers only.
- **Unit tests:** `scripts/tests/test_review.py`.

## 2026-12-25 Verification

- **Acceptance tests** (`scripts/tests/test_review_acceptance.py`): written by an agent that saw
  only the frozen contract, on a checkout without the implementation (`SDD-035`). First run: 22
  findings in 60 tests. Implementation defects, all fixed: section names in messages without
  `##`, no `id` for the header, no heading `In short`, and a fingerprint that kept a comment
  behind `status`. One test defect: it compared the kind with its case.
- **Independent review** (`SDD-043`): 5 blockers and 15 minor findings, all fixed, each with a
  test where a program can check it. The blockers: a view without `kind` ended the check with a
  traceback; surplus cells of a table, a second table of risks, and changes inside code were lost
  on the page without a word.
- **Accessibility:** axe-core found nothing in WCAG 2.2 AA at 320, 390, and 1,440 pixels,
  light and dark, in Chromium. Not tried: Firefox, Safari, and a screen reader.
- **Security test** (`SCT-022`): no foreign code ran and nothing was loaded. One medium and two
  low findings, all fixed, each with a test. The page now shows text behind an opening code
  fence and every invisible character, lists each file that the fingerprint covers with the way
  the page shows it, and leaves out files that Git ignores. It no longer reads a previous
  version through a symlink. Wide tables and long runs of backticks take linear time.

## 2026-12-25 Open: trial with two people

`STV-048` asks for a trial before the first release with this feature: two people who do not
know a contract say after three minutes with its page what it is about, what changes, and what
is to be approved. The result goes here.
