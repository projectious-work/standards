---
title: Command that sets release tags
status: adopted
recorded: 2026-12-24
source: owner's feature list for v5.0.0
roadmap: RM-38
---

## Problem or opportunity

Release tags are set by hand after the squash merge, which is slow and invites
mistakes.

## Proposal

A command that checks version, changelog, tree, and approval of the merged
release or release candidate and then creates the annotated tag.

## Decision

The owner adopted the idea on 2026-12-24 for a release after v5.0.0.

## Open questions

- Who runs it? Pushing tags is not possible from every environment.
