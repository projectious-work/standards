---
title: Reviews that account for every changed file
status: adopted
recorded: 2026-12-26
source: reviews of the public repositories open-code-review and ponytail, requested by the owner
roadmap: RM-62
---

## Problem or opportunity

`SEC-020` to `SEC-024` describe a security review step by step. For every other review
of a change, `VER-014` to `VER-016` only say to check the evidence first. Nobody has to
say which files were read, and agents tend to read a long change selectively.

## Proposal

Five rules (`VER-048` to `VER-052`): each changed file is reviewed or skipped with a
reason, callers are read too, a finding names a concrete case, a second check drops only
what is refuted, and changed behavior is listed apart from findings. A command that
makes the list from git and checks the record follows with its own specification.

## Decision

The owner adopted the idea on 2026-12-26 for v5.1.0.

## Open questions

- Does the command find real gaps in the first ten reviews, or do reviewers only fill in the list?
