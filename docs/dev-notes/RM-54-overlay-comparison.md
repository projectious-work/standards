# RM-54 Visual comparison by overlay

## 2026-12-25 Implementation

- **Scope:** `EVD-018`. It adds to `EVD-011` and does not replace the list of differences.
- **No tool:** the standards name none (`STD-014`); image editors and a few lines of CSS
  can do it.
- **Not tried yet:** the trial of RM-10 did not use an overlay.

## 2026-12-27 Released in v5.1.0

- **Roadmap item:** RM-54, released in v5.1.0 (release commit 4cd59d4).
- **Checks on the release content:** 697 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, v4.2.0, and v5.0.0. The
  published tag was cloned, installed in an empty repository, and checked.
