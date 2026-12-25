# RM-38 Command that sets release tags

## 2026-12-25 Implementation

- **Scope:** the command `standards.py release-tag`, the module
  `src/standards_tool/releases/`, and the recommendation `GIT-077`.
- **Specifications:** `standards@v9`, `standards-architecture@v11`,
  `standards-release-tag@v1`.
- **The command does not push:** the tool stays offline, and the push of a tag is
  refused in some environments of agents. There a person runs the same command.
- **The approved commit is required:** at GitHub the head of a pull request stays
  available as `refs/pull/<number>/head` after its branch is deleted.
- **Tried on real releases:** in a copy without the tags, the command set `v4.2.0` on
  the commit that has the tag today, and refused `v4.1.0` with the approved commit of
  another release.
- **Moved:** the options parser from `scaffold` to `foundation`, and the form and order
  of release tags from `commands` to `releases`.
- **Time:** about one second for a history of 10,000 commits.
- **Limit:** the command cannot verify that the named approval was given.
- **Tests:** `scripts/tests/test_release_tag.py`.
