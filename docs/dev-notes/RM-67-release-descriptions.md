# RM-67 Every GitHub release describes itself

## 2026-12-27 Implementation

- **Cause:** the GitHub release of v5.0.0 had only a summary and a link to the changelog,
  although `DOC-061` already demanded sections. `GIT-036` did not mention the description,
  `GIT-035` and `DOC-081` called the changelog entry the release notes, and no approval
  showed the text.
- **Scope:** `DOC-060` and `DOC-081`, `GIT-035` and `GIT-036`. `DOC-061` gets the section
  Removed, which *Keep a Changelog* has too. No rule ID is new.
- **Private repositories:** SHOULD only, because the `DOC` rules cover public ones.
- **No automatic check:** the text is in the release pull request, so the approver sees it.
  `release-tag` contacts no server and cannot read it.

## 2026-12-28 Released in v5.2.0

- **Roadmap item:** RM-67, released in v5.2.0 (release commit f0d5ce7).
- **Checks on the release content:** 697 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.2.0, v5.0.0, and v5.1.0. The
  published tag was cloned, installed in an empty repository, and checked.
