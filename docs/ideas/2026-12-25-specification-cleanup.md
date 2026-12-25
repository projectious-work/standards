---
title: Specifications say only what holds today
status: adopted
recorded: 2026-12-25
source: first review of all specifications (RM-33)
roadmap: RM-48
---

## Problem or opportunity

The first review of all specifications found statements that no longer hold, five
requirements that two specifications repeat, and two catalogs that describe the
same commands. The development note of RM-33 lists them. `standards-authoring` has
79 of at most 80 requirements, so its next addition would exceed the limit.

## Proposal

New versions of `standards`, `standards-architecture`, and `standards-authoring`
that correct these places. Nothing changes for users.

The new version of `standards-architecture` also marks each protection of its
threat model as `met`, `partly met`, `planned`, or `out of scope`, and links the
evidence for `met` (`SEC-037`, mandatory since v5.0.0). The frozen version cannot be
changed.

## Decision

Adopted with the approval of the pull request that records the review, because
`SPL-050` makes each change a roadmap item.

## Open questions

None.
