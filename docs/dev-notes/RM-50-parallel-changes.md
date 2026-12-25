# RM-50 Parallel changes do not stop each other

## 2026-12-25 First part

- **Scope:** points 1, 2, 3, and 5 of the
  [idea](../ideas/2026-12-25-parallel-changes.md). Point 4 follows with a new version
  of `standards-authoring`.
- **Tests:** `test_sau_011` accepts new skills and new wording without an edit and still
  fails when an entry of v3.0.0 disappears. `test_sau_014` compares a skill with
  v3.0.0 only when its sources are unchanged. This is one skill now; before, the list
  left six. The golden test of the generator is unchanged.
- **Missing tag:** the release commit is recognized by its title
  `chore(release):` (`GIT-035`), so no option is new and no specification changes
  (`STA-045` refers to `SPL-042`). A tag that exists with other content stays an error.
- **Weakened checks:** the first two points weaken checks. The owner approved the plan
  on 2026-12-25; the merge needs their approval too (`GIT-076`).
