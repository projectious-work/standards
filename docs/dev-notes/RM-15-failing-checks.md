# RM-15 Failing checks are repaired instead of approved

## 2026-12-24 Implementation

- **Origin:** the owner's decisions of 2026-12-22 in issue 66 (comments of 20:47
  and 21:08 UTC).
- **Scope:** `GIT-074` to `GIT-076` replace `GIT-058`; `BUD-021` to `BUD-023`
  are new, and `BUD-013` is retired. New IDs, because the intent changed
  (`STD-018`). `BUD-012` (one rerun) already matched the decision.
- **What counts as a deletion:** history or data that the repository cannot
  restore. Removing a file in a commit or a merged work branch does not count.
- **Specification freezes:** they stay with releases, as in `GIT-058`.
- **Skipped checks:** an unexpectedly skipped required check is treated like a
  failing one, as the decision suggested.
- **Former risky classes:** security-relevant changes, migrations, and breaking
  changes now follow `approval.mode`. In `owner` and `second-person` mode a
  person still approves them. In `pre-approved` mode only a change inside a
  declared class can be merged without one.
- **No new approval mode:** the approval of a second model in `GIT-076` is an
  additional condition. It does not replace the approval of the declared mode,
  in line with `ANI-072`.
- **Repair limit:** two attempts is a starting value, not a measured one.
- **Version:** major (`STD-020`), because agents in every product must newly
  act on the rules.
- **No tool check:** `standards.py` does not verify the rules.

## 2026-12-25 Released in v5.0.0

- **Roadmap item:** RM-15, released in v5.0.0 (release commit 1b430b6).
- **Checks on the release content:** 568 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, and v4.2.0. The published
  tag was cloned, installed in an empty repository, and checked.
