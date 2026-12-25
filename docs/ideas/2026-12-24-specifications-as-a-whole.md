---
title: Checks and reviews of all specifications together
status: adopted
recorded: 2026-12-24
source: owner's feature list for v5.0.0
roadmap: RM-33
---

## Problem or opportunity

`check-specs` checks each specification and its `basis`, but not broken
requirement IDs, repeated requirements, or growing size. Complexity builds up
unnoticed.

## Proposal

Checks for references, overlaps, and size, and a review before each major release
(`SPL-047` to `SPL-051`).

## Decision

The owner adopted the idea on 2026-12-24 for v5.0.0.

## Open questions

- Are 80 requirements and 60% shared wording good limits? They are starting values.
