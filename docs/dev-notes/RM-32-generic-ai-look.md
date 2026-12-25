# RM-32 Interfaces without the generic AI look

## 2026-12-24 Implementation

- **Scope:** `UID-037` to `UID-040`.
- **Reason instead of ban:** the patterns are allowed when the brand defines them or
  the design file gives a reason. A pure ban leads to the next default look.
- **Review:** by someone who did not design the view, on the screenshots that
  `UID-029` already requires.
- **No tool check:** a search for class names would find little and miss the look.

## 2026-12-25 Released in v5.0.0

- **Roadmap item:** RM-32, released in v5.0.0 (release commit 1b430b6).
- **Checks on the release content:** 568 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, and v4.2.0. The published
  tag was cloned, installed in an empty repository, and checked.
