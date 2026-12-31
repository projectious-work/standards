# RM-80 Tests that prove a fault, and no leftovers

## 2026-12-30 Rules

- **Scope:** `VER-072` (the test of a fix fails without the fix), `ARC-091` (a change removes what it
  makes unused), and one smell in `REF-016` (code made for one test). All are recommendations.
- **Origin:** `docs/ideas/2026-12-30-weakened-tests-and-checks.md`.
- **Security fixes** keep their stricter rule `SEC-025`.
- **No tool for unused code yet:** in a trial on this repository, Skylos named 5 unused imports and
  2 unused constants correctly. Which tool fits each language needs a trial of its own.
- **Briefing of the verification standard:** the sentence on property-based tests left the
  briefing, to make room for `VER-072`. The rules on them are unchanged.

## 2026-12-30 Released in v5.5.0

- **Roadmap item:** RM-80, released in v5.5.0 (release commit 6334a6a).
- **Checks on the release content:** 960 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.2.0, v5.0.0, v5.1.0,
  v5.2.0, v5.3.0, and v5.4.0. The
  published tag was cloned, installed in an empty repository, and checked.
