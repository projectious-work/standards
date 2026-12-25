# RM-21 Mutation testing shows whether tests find faults

## 2026-12-24 Implementation

- **Scope:** `VER-047` in the verification standard.
- **No threshold:** a fixed score invites tests written for the score, and some
  faults do not change the behavior.
- **Limited to changed critical code,** because full runs are slow and all gates
  run locally (`VER-002`).
- **Tools:** not named; they belong in the language guides once used.
- **No tool check:** `standards.py` does not verify the rule.

## 2026-12-25 Released in v5.0.0

- **Roadmap item:** RM-21, released in v5.0.0 (release commit 1b430b6).
- **Checks on the release content:** 568 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, and v4.2.0. The published
  tag was cloned, installed in an empty repository, and checked.
