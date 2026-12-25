# RM-16 Mandatory rules for coverage, evaluations, and model-based checks

## 2026-12-24 Implementation

- **Origin:** the owner's request of 2026-12-24 to make the recommendations of
  RM-12 and RM-13 mandatory in v5.0.0.
- **Scope:** `VER-045`, `ABL-044`, `SEC-037`, and `ANI-072` change from SHOULD to
  MUST. They keep their IDs, because their intent is unchanged (`STD-004`).
- **Not included:** `SDC-024` and `SDC-025` stay recommendations, because not
  every environment can keep credentials outside.
- **Exceptions kept:** a recorded reason for zero items in `VER-045`, and the
  approval modes built into agent harnesses in `ANI-072`.
- **Relation to `GIT-076`:** the approval of a second model there is an additional
  condition and does not replace the approval of the declared mode.
- **Version:** major (`STD-020`), because products must newly act on the rules.
- **Little experience:** the rules are a few days old and have not been tried in
  other repositories.
- **Own checks:** `sync --check`, `check-specs`, and the consumer `check` did not
  report how many items they checked. RM-23 closes this gap.

## 2026-12-25 Released in v5.0.0

- **Roadmap item:** RM-16, released in v5.0.0 (release commit 1b430b6).
- **Checks on the release content:** 568 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, and v4.2.0. The published
  tag was cloned, installed in an empty repository, and checked.
