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
