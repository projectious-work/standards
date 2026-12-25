# RM-22 Remove the completed migrations to v3.0.0

## 2026-12-24 Implementation

- **Origin:** the owner's request of 2026-12-24 to remove `MIG-001` to `MIG-007`
  in v5.0.0.
- **Scope:** `migrations.md` is removed, and its rules are retired. Their IDs, and
  the IDs they had before v3.0.0, are listed in the standards they served. The
  new last sentence of `STD-005` allows this.
- **What stays:** `MIG-003` and `MIG-004` were not migrations but lasting
  guarantees. Frozen versions never change, so versions without `kind` and tags
  with `spec/` paths exist for good. `SPL-046` keeps both guarantees.
- **Tool:** the behavior of `check-specs` is unchanged; one message no longer
  cites `MIG-002`. It still reports a root `spec/` directory, because otherwise
  its specifications would be skipped without notice.
- **Not checked:** whether another repository still needs a migration. Such a
  repository finishes it with v4.2.0 first.

## 2026-12-25 Released in v5.0.0

- **Roadmap item:** RM-22, released in v5.0.0 (release commit 1b430b6).
- **Checks on the release content:** 568 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, and v4.2.0. The published
  tag was cloned, installed in an empty repository, and checked.
