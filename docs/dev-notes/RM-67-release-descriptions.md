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
