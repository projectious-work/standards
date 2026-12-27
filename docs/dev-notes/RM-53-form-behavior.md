# RM-53 Forms that keep input and explain errors

## 2026-12-25 Implementation

- **Scope:** `UID-048` to `UID-053`, all with SHOULD.
- **When to check:** sources disagree. The reviewed repository recommends a check when
  the user leaves a field; the GOV.UK Design System advises against it. The rules follow
  GOV.UK.
- **Sources:** the rules are written from the linked primary sources. No text or code was
  taken from the reviewed repository.
- **Not tried yet:** no product form was built or checked with the rules.

## 2026-12-27 Released in v5.1.0

- **Roadmap item:** RM-53, released in v5.1.0 (release commit 4cd59d4).
- **Checks on the release content:** 697 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, v4.2.0, and v5.0.0. The
  published tag was cloned, installed in an empty repository, and checked.
