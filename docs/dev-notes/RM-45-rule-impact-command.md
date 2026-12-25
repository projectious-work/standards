# RM-45 Command that shows what depends on a rule

## 2026-12-24 Implementation

- **Scope:** the command `standards.py impact`, the module
  `src/standards_tool/impact/`, and the recommendation `STD-026`.
- **Specifications:** `standards@v7`, `standards-architecture@v8`,
  `standards-rule-impact@v1`.
- **Search at each call:** a stored graph could be out of date. A search of this
  repository takes about half a second.
- **Ranges:** `ABC-001` to `ABC-009` counts as a citation of the rules in between.
- **Limit:** a text that repeats a rule without its ID is not found.
- **Tests:** `scripts/tests/test_impact.py`.

## 2026-12-25 Released in v5.0.0

- **Roadmap item:** RM-45, released in v5.0.0 (release commit 1b430b6).
- **Checks on the release content:** 568 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, and v4.2.0. The published
  tag was cloned, installed in an empty repository, and checked.
