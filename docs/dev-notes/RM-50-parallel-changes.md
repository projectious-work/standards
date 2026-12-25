# RM-50 Parallel changes do not stop each other

## 2026-12-25 All points

- **Scope:** all points of the [idea](../ideas/2026-12-25-parallel-changes.md); point 4 in a
  smaller form.
- **Tests:** `test_sau_011` accepts new skills and new wording without an edit and still
  fails when an entry of v3.0.0 disappears. `test_sau_014` compares a skill with
  v3.0.0 only when its sources are unchanged. This is one skill now; before, the list
  left six. The golden test of the generator is unchanged.
- **Missing tag:** the release commit is recognized by its title
  `chore(release):` (`GIT-035`), so no option is new and no specification changes
  (`STA-045` refers to `SPL-042`). A tag that exists with other content stays an error.
- **Weakened checks:** the first two points weaken checks. The owner approved the plan
  on 2026-12-25; the merge needs their approval too (`GIT-076`).
- **Changelog:** `.gitattributes` sets `CHANGELOG.md merge=union`. Trial with this branch and
  the open pull requests 102, 104, 105, 106, 108, and 110, merged one after the other: without
  the setting, five of the six conflicted in `CHANGELOG.md`; with it, none did, and all 18 added
  lines were kept. The other conflicts were in the hand-written lists that this change removes.
- **Limits:** GitHub does not apply the setting, so a pull request can still show a conflict
  until `main` is merged into its branch with git. After a release, check that the entry stands
  under `[Unreleased]` and not in the released section.

## 2026-12-25 Released in v5.0.0

- **Roadmap item:** RM-50, released in v5.0.0 (release commit 1b430b6).
- **Checks on the release content:** 568 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, and v4.2.0. The published
  tag was cloned, installed in an empty repository, and checked.
