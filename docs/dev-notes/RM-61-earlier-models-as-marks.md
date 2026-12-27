# RM-61 Earlier models as marks in the model charts

## 2026-12-26 Implementation

- **Scope:** `MRT-023`, a review of the families in `MRT-018`, the key `reference` of a
  model, and the marks in the price view. Specification: `standards-model-routing@v5`.
- **First earlier models here:** Claude Opus 5 and 4.8, Claude Sonnet 5, GPT-5.6 Sol, and
  GPT-5.5, with scores that the pages of the benchmarks show for them. This was not a full
  refresh; `refreshed` stays, and no route changes.
- **Levels:** the entry of an earlier model lists only the levels with a score, because no
  other level is of use for a mark.
- **Where the marks are:** in the charts for coding, debugging, operations, and physics. The
  charts for all task types, review, research, and 3D design have none, because no earlier
  model has the scores; the page names the models.
- **Same bytes:** the style of the marks is written only into a drawing that has marks, so
  `pareto.svg` and `matrix.svg` of this repository did not change.
- **Tests:** six new ones for M2.11, M4.14 to M4.16, and M5.13. The charts for debugging and
  coding were looked at in a browser.

## 2026-12-27 Released in v5.1.0

- **Roadmap item:** RM-61, released in v5.1.0 (release commit 4cd59d4).
- **Checks on the release content:** 697 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, v4.2.0, and v5.0.0. The
  published tag was cloned, installed in an empty repository, and checked.
