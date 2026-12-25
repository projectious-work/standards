# RM-41 Agent memory with source, date, and expiry

## 2026-12-24 Implementation

- **Scope:** `AUS-029` to `AUS-032`.
- **No file format:** the rules name the information, not field names, because
  harnesses store memory in different ways (`STD-014`).
- **Deletion:** a correction explains what it replaces but does not repeat data that
  has to be deleted.
- **No tool check:** `standards.py` does not read agent memory.

## 2026-12-25 Released in v5.0.0

- **Roadmap item:** RM-41, released in v5.0.0 (release commit 1b430b6).
- **Checks on the release content:** 568 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, and v4.2.0. The published
  tag was cloned, installed in an empty repository, and checked.
