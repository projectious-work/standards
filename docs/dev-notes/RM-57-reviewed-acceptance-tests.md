# RM-57 Acceptance tests are tested before they count

## 2026-12-25 Implementation

- **Scope:** `SDD-056` and `SDD-057`, both with SHOULD. They apply where the two tracks of
  `SDD-034` apply, that is for user-facing behavior.
- **Barrier unchanged:** the reviewer sees the contract and the tests, never the
  implementation. Findings do not reach the implementation track.
- **A missing interface counts as the right reason:** the acceptance tests use only public
  interfaces, so an unknown command or a missing route is what the freeze commit shows.
  A broken fixture or a typing error in the test is not.
- **Cost:** one more review, at most two rounds (`BUD-008`), and one test run.
- **Not tried yet:** no phase has used the rules. The first one should record how many
  faults in tests the review found.

## 2026-12-27 Released in v5.1.0

- **Roadmap item:** RM-57, released in v5.1.0 (release commit 4cd59d4).
- **Checks on the release content:** 697 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, v4.2.0, and v5.0.0. The
  published tag was cloned, installed in an empty repository, and checked.
