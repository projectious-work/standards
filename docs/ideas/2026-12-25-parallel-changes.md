---
title: Parallel changes do not stop each other
status: adopted
recorded: 2026-12-25
source: first learning run over finished work (RM-44)
roadmap: RM-50
---

## Problem or opportunity

Several agents change this repository at the same time. The first learning run found
five causes that stopped them again and again: tests with hand-written lists of
changed skills, missing specification tags that only a person can set, a new approval
after each resolved conflict, conflicts in `CHANGELOG.md`, and a misleading message
in a clone without tags.

## Proposal

1. The tests compute which skills changed.
2. A missing tag is a warning, and an error only on a release commit.
3. An approval can cover the resolution of conflicts (`GIT-078`).
4. Each change writes its changelog entry into its own file.
5. The message about a missing tag also names `git fetch --tags`.

## Decision

The owner adopted all five on 2026-12-25.

Point 4 is replaced by a smaller means with the same effect: `.gitattributes` lets git
keep the entries of both sides in `CHANGELOG.md`. The approval of the pull request decides
on this replacement.

## Open questions

- If git's own merge is not enough, point 4 comes back. It changes `STA-037` and `SAU-062`
  and needs new versions of `standards-architecture` and `standards-authoring`.
