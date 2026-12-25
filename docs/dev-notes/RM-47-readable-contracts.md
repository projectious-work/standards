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

## 2026-12-25 Redesign after the first reading test

- **Why:** the owner read a page of version 1 and found it long, the diagrams hard to read, and
  the start of the contract unclear. Specifications: `standards-architecture@v10`,
  `standards-contract-review@v2`.
- **Rulebook:** `standards/review-parts.toml` holds names, order, questions, and dependencies.
  How a part is shown stands in `src/standards_tool/review/essentials.py`.
- **Drawings:** module `src/standards_tool/drawing/`. The first sizes gave text that was too small
  at the width of the page; the sizes in the contract come from a trial with the largest
  allowed drawing.
- **Theme:** module `src/standards_tool/theme/`; a page names the theme with its digest.
- **Left out on purpose:** parts that a reader operates, such as a prototype. They need program
  code in the page and come with their own specification.
- **Acceptance tests** (`scripts/tests/test_review_acceptance.py`): rewritten for the journeys of
  version 2 by the author of the implementation, not by a second agent as `SDD-035` asks.
  The specification pages of this repository were made with the tool and looked at in light and
  dark, at 1,280 and 390 pixels. axe-core found nothing in WCAG 2.2 AA at 360 and 1,280 pixels.
  Not tried: Firefox, Safari, and a screen reader.

- **Security test of the redesign** (`SCT-022`, by another agent): no foreign code ran and
  nothing was loaded. Two medium findings (F10, F11) and two low ones (F12, F13), all fixed,
  each with a test. F10: some text that the approval covers was missing on the page, such as
  text before the first section of `summary.md`, the text of an image, and comments in the data
  of a drawing. F11: a theme could hide changed words by its colors, and an embedded typeface
  can show other letters than the text has. Changed words now use pairs of colors that the check
  of a theme covers. For typefaces, a named residual risk of the contract, the page
  shows a warning in a typeface of the system.
  The retest found one more case of F10, a code block before the first option, also fixed.

- **Independent review** (`SDD-043`, by an agent that wrote none of the code): 6 blockers and ten
  minor findings against the frozen contract. Fixed: a line with a corner could lie on another
  line, texts beside vertical lines could touch the name of a zone or another line, a translation
  lost the options side by side, `SPL-054` named a wrong column, lines of text were longer than 80
  characters, and the titles of screens were missing. The minor ones are fixed too, except four
  messages that the contract does not list: they stay, because without them an author would not
  learn the cause; the next version of the contract should list them.
- **Strength of the tests:** the reviewer broke the code in more than 20 places, and no test
  noticed it. After new tests, each of these errors that was tried again makes at least one test fail. Widths,
  the contents beside the text, and the print view are checked through the rules of the style
  sheet, and were looked at in Chromium.

## 2026-12-25 Trial of the page

`STV-048` asks for a trial before the first release with this feature: two people who do not
know a contract say after three minutes with its page what it is about, what changes, and what
is to be approved. Asked whether the two people had read the page and what they answered, the
owner wrote on 2026-12-25 that they had looked at it together and that everything was fine
("Die Freigabeseite haben wir geguckt, und passt, ist alles in Ordnung"). Not recorded: how
many people read it, how long, and what each of them answered. The page showed
`standards-contract-review@v2` and `standards-architecture@v10`, made with the tool at `e7cc07b`.

## 2026-12-25 Released in v5.0.0

- **Roadmap item:** RM-47, released in v5.0.0 (release commit 1b430b6).
- **Checks on the release content:** 568 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, and v4.2.0. The published
  tag was cloned, installed in an empty repository, and checked.
