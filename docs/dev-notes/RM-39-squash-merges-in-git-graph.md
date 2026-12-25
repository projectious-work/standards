# RM-39 Git graph that shows the branches behind squash merges

## 2026-12-25 Implementation

- **Scope:** `scripts/git-graph.py` 1.1.0. Specification: `standards-git-graph@v1`.
- **Source of the link:** the number at the end of the title and
  `refs/pull/<n>/head`. The tool stays offline; the user fetches the references.
- **Order:** git knows nothing of the link, so the script arranges the commits
  itself when there is one. Without links the order of git stays.
- **Limit:** the name of a deleted branch is not in git, so the page shows the
  number of the pull request.
- **Trial:** on this repository with all pull requests fetched, 91 squash merges were
  linked. The page was looked at in a browser, light, dark, and 360 pixels wide.
- **Review:** two rounds by a second agent. They found wrong links when several titles
  name one number, valid links lost through a cycle, a crash on a very long number,
  and a slow search; all are repaired and have tests.
- **Partial clones:** git can still fetch missing files by itself. Blocking this was tried
  and dropped, because the page then lost changelogs or was not written at all.
- **Also repaired:** the graph lines had gaps between rows, and long text in the
  details was cut off.
