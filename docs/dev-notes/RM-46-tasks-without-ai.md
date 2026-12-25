# RM-46 Tasks are sorted before agents get them

## 2026-12-24 Implementation

- **Scope:** `AUS-028`, a recommendation.
- **Different from the source:** the two questions about damage and detection are our
  own wording, so that the choice can be checked.

## 2026-12-25 Released in v5.0.0

- **Roadmap item:** RM-46, released in v5.0.0 (release commit 1b430b6).
- **Checks on the release content:** 568 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, and v4.2.0. The published
  tag was cloned, installed in an empty repository, and checked.
