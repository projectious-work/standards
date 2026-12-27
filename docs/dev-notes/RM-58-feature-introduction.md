# RM-58 The contract says how users get to know a feature

## 2026-12-25 Implementation

- **Scope:** `SDD-058` with SHOULD. No new part of the approval page and no new check.
- **No fixed form:** the reviewed instructions ask for a dialog that explains each larger
  feature once. The rule leaves the form open, because a dialog stands between users and
  their task.
- **Not tried yet:** no specification was written with the rule.

## 2026-12-27 Released in v5.1.0

- **Roadmap item:** RM-58, released in v5.1.0 (release commit 4cd59d4).
- **Checks on the release content:** 697 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, v4.2.0, and v5.0.0. The
  published tag was cloned, installed in an empty repository, and checked.
