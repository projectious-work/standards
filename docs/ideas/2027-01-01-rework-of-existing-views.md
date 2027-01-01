---
title: Existing interfaces are improved, not replaced
status: adopted
recorded: 2027-01-01
source: review of the skill Unslop, requested by the owner
roadmap: RM-83
---

## Problem or opportunity

- The design procedure (`UID-041`) covers new views and changed structures. Nothing says how far
  a rework of an existing view goes, so an agent may redesign a view that was good.
- Some typical patterns of generated designs are missing in `UID-038`.

## Proposal

Two recommendations in our own words, after reading
[Unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky (commit 86c7e48, CC BY 4.0):

1. Findings set the extent of a rework (`UID-054`).
2. Five more patterns need a reason (`UID-055`).

Unslop itself is not used. It sets typefaces, weights, and colors, which the brand decides here
(`UID-009`), and it publishes no measurement of its effect.

## Decision

The owner adopted both on 2027-01-01.

## Open questions

- Do agents leave a good view alone with `UID-054`? Not measured.
