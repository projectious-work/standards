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

## Open questions

- Point 4 changes `SAU-062` and needs a new version of `standards-authoring`.
