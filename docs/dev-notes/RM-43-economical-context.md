# RM-43 Economical use of context

## 2026-12-24 Implementation

- **Scope:** `BUD-028` to `BUD-030` and `ABL-052`.
- **Strength:** SHOULD, because no check can enforce them and the effect was not
  measured here.
- **Prompt cache:** the recommendation names no provider and no price, because both
  change.

## 2026-12-25 Released in v5.0.0

- **Roadmap item:** RM-43, released in v5.0.0 (release commit 1b430b6).
- **Checks on the release content:** 568 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, and v4.2.0. The published
  tag was cloned, installed in an empty repository, and checked.
