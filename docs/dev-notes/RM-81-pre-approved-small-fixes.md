# RM-81 Small fixes can be merged without a question

## 2026-12-30 Rule

- **Scope:** `GIT-079`, the class `small-fix`, and its value in the settings schema.
- **Origin:** `docs/ideas/2026-12-30-pre-approved-small-fixes.md`.
- **Opt-in:** no repository gets the class without the owner's change of its `standards.toml`
  (`GIT-059`). This repository stays in mode `owner`.
- **The test is a condition here:** `VER-072` only recommends to show that the test fails without
  the fix. Without a person in between, the class requires it.
- **Why a number:** `GIT-074` puts a change that is not certainly in a class outside it. "Small"
  without a number would leave that to the agent. The 50 lines are a starting value.

## 2026-12-30 Released in v5.5.0

- **Roadmap item:** RM-81, released in v5.5.0 (release commit 6334a6a).
- **Checks on the release content:** 960 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.2.0, v5.0.0, v5.1.0,
  v5.2.0, v5.3.0, and v5.4.0. The
  published tag was cloned, installed in an empty repository, and checked.
