---
title: Git graph that shows the branches behind squash merges
status: adopted
recorded: 2026-12-24
source: owner's feature list for v5.0.0
roadmap: RM-39
---

## Problem or opportunity

A squash merge appears as a single commit; its branch and commits are invisible
once the branch is deleted.

## Proposal

`git-graph.py` links a squash commit to its pull request through the number in
the title and to the commits of `refs/pull/<n>/head`, if they were fetched.

## Decision

The owner adopted the idea on 2026-12-24 for a release after v5.0.0.

## Open questions

Answered in `standards-git-graph@v1`:

- What does the graph show for hosts without such references? The same as before.
