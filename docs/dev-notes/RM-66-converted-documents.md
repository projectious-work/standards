# RM-66 Converted documents are checked against the original

## 2026-12-26 Rules

- **Scope:** `EVD-019` and `EVD-020`, both SHOULD.
- **Trial with markitdown 0.1.10, two files made for it:** a hidden paragraph, white
  letters in Word, and a hidden sheet in Excel appeared without a mark. The header of the
  Word file and a formula without a stored value were missing without a mark. PDF files
  and other converters were not tested.

## 2026-12-27 Released in v5.1.0

- **Roadmap item:** RM-66, released in v5.1.0 (release commit 4cd59d4).
- **Checks on the release content:** 697 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, v4.2.0, and v5.0.0. The
  published tag was cloned, installed in an empty repository, and checked.
