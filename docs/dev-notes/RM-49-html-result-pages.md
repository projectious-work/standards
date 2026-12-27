# RM-49 Skill for good HTML pages

## 2026-12-25 Standard and skill

- **Origin:** `docs/ideas/2026-12-25-html-result-pages.md`. Ideas come from the two
  sources named there, no text or code.
- **Scope:** new standard `html-result-pages.md` (`HTM-001` to `HTM-034`), kind
  `practice`, with its own skill `s-html-pages`.
- **From the sources:** when a page helps, the forms, notes beside the thing they
  explain, live variants, editors that export text, one file, SVG drawings, the token
  cost.
- **Added:** one reader and one purpose, nothing important behind a fold, no network,
  readable without scripts, keyboard, escaping, data class, checks before handover.
- **Own standard, not a section of the user-interface standard:** a result page has no
  design file, release, or look review. `HTM-001` says which of those rules still apply.
- **No agent product:** hosted private pages are one way to hand over a page
  (`STD-014`, `HTM-030`). The approval page of specifications stays with
  `standards-contract-review` (`HTM-002`).
- **Always-on text:** stays at 1,086 of 1,100 words, because the descriptions of
  `s-git-branching`, `s-repository-settings`, `s-agent-building`, and `s-roadmap` became
  shorter.
- **Version:** a minor release is enough. The rules bind only someone who makes such a
  page.
- **Trial:** one page with an editor was built from the frame. Page and frame were
  opened offline in Chromium at 320, 390, and 1,440 pixels, light and dark; axe-core
  found nothing in WCAG 2.2 AA. The trial showed that the name of a row scrolled out of
  sight on a phone; `HTM-022` and the frame now cover it.
- **Not tried:** whether agents make better pages with the skill than without, Firefox,
  Safari, and a screen reader.

## 2026-12-25 Views, theme, and drawings

- **Reason:** the owner wants the content to decide which views a page has, a look that a
  company can exchange, and drawings that read better than exported diagrams.
- **Views (`HTM-007` to `HTM-009`):** a table with a condition and with what each view
  brings along. The names are shared with the catalog of the approval page (RM-47);
  `chart`, `matrix`, and `history` are added here. The conditions and numbers in the
  table are a judgement, not measured.
- **Theme (`HTM-023` to `HTM-025`):** the roles are shared with RM-47 too; `link` and
  `series-1` to `series-3` are added here, because a brand can forbid its accent for links
  and limit the colors of a chart. The standards hold the format and a neutral theme;
  the brand repository of the company holds its own.
- **From the example pages, read as a clone at `1787245`:** heading, one sentence, then one
  view; narrow text and wide drawings; three sizes of headings. Not taken over: small
  capitals as labels, text at 10 to 12 pixels, and a colored stripe on a card (`UID-038`).
- **What the examples lack (searched in the 20 pages):** none has a dark appearance, two
  handle keys. In the flowchart, two boxes cover others at 1,280 pixels, therefore the
  sentence on overlaps in `HTM-020`.

## 2026-12-25 Results of the other skills

- **Reason:** the owner asked whether what existing skills deliver matches this standard.
- **Read:** twelve kinds of results. Three are pages (git graph, model charts,
  specification review); nine are text or files. `HTM-010` maps each to its views. The
  check led to the views `matrix` and `history`.
- **Git graph, measured at 390 pixels:** the subject of a commit is cut after about eight
  characters, text has 12 to 14 pixels, the marks are explained in words only, and the
  title does not state a result.
- **Model charts:** the title is a question, and the table of contents fills the first
  screen. Both pages carry their own colors.
- **Not changed here:** the code of both commands; that is RM-51. Another change to the git graph (RM-39)
  is waiting, and where a repository names its theme is decided with RM-47. A sample of
  the git graph in the look of the owner's brand exists outside this repository.
- **Checked:** all 534 unit tests and `sync --check` pass. The new frame was opened
  offline in Chromium at 320, 390, and 1,440 pixels, light and dark: nothing overflows,
  and axe-core finds nothing in WCAG 2.2 AA.

## 2026-12-25 One format for the theme

- **Reason:** `UID-044` to `UID-047` (RM-47) define the theme for all generated pages.
  `HTM-024` and `HTM-025` now refer to them instead of describing a second format. The
  frame carries the values of `standards/theme.toml`; the role `mark` is gone, because the
  format has its own table for the logo.

## 2026-12-27 Released in v5.1.0

- **Roadmap item:** RM-49, released in v5.1.0 (release commit 4cd59d4).
- **Checks on the release content:** 697 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, v4.2.0, and v5.0.0. The
  published tag was cloned, installed in an empty repository, and checked.
