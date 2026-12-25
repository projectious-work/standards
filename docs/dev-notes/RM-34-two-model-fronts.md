# RM-34 Separate Pareto lines for frontier and open models

## 2026-12-24 Implementation

- **Scope:** `MRT-021`, `MRT-022`, a wider `MRT-006`, and the charts.
  Specification: `standards-model-routing@v2`.
- **Closed weights stand for the frontier:** the file knows open and closed weights,
  not "frontier", and any other border would be a matter of opinion.
- **Unusable models are compared now:** before, a model without an access was a
  cross outside the comparison, so no open model could appear on a line here.
- **Open models in this repository:** Kimi K3.1 Pro, DeepSeek V4.1 Flash 1214, and
  GLM 5.4, with scores of the official board of Terminal-Bench 4.1. No access offers
  them, so no route changes because of them.
- **Benchmark for debugging:** Terminal-Bench now stands for debugging, and
  FrontierCode for coding only. Before, both types rested on FrontierCode, which has
  no published open-model scores that may be stored. The route for debugging moves
  from Sonnet 5.6 at `xhigh` to Sonnet 5.6 at `max`; the fallback stays Opus 5.6.
- **Limits of the data:** only the charts for debugging and physics show open models.
  The price of Kimi K3.1 Pro comes from a report, because the tables of the
  provider's page could not be read. This was not a full refresh; `refreshed` stays.
- **Tests:** two new ones for the two lines and for retired models. The page was
  looked at in a browser, light and dark.

## 2026-12-25 Released in v5.0.0

- **Roadmap item:** RM-34, released in v5.0.0 (release commit 1b430b6).
- **Checks on the release content:** 568 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, and v4.2.0. The published
  tag was cloned, installed in an empty repository, and checked.
