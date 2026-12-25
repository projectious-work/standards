# RM-7 Layered settings with a query command

## 2026-12-24 Implementation

- **Origin:** the owner's idea and decision of 2026-12-19 (project values stay
  in `standards.toml`; the query is a command of `standards.py`), and the
  request of 2026-12-24 to bring it to `main` for v5.0.0.
- **Scope:** `standards/settings.toml`, `PRF-039` to `PRF-042`, the settings
  schema, `src/standards_tool/repository/tunable.py` and `config.py`, and the
  sentence with tuned numbers in the generated views.
- **Specifications:** `standards@v6`, `standards-architecture@v7`,
  `standards-settings@v1`.
- **Choice of values:** numbers that one rule owns and that no other file of a
  repository holds. The function length and the age limit of `models.toml` were
  left out for that reason.
- **Different from the idea:** no policy `locked`, because a value nobody may
  change is a rule. The upper limit of `agents.review_rounds` moved from the
  schema to the policy, so that an exception can raise it.
- **Not used yet:** no profile has a default of its own. The list supports it
  and tests cover it.
- **Tests:** `scripts/tests/test_config.py`.

## 2026-12-25 Released in v5.0.0

- **Roadmap item:** RM-7, released in v5.0.0 (release commit 1b430b6).
- **Checks on the release content:** 568 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, and v4.2.0. The published
  tag was cloned, installed in an empty repository, and checked.
