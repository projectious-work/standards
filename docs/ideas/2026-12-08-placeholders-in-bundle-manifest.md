---
title: Report placeholders in the bundle manifest
status: adopted
recorded: 2026-12-08
source: review of the standards-authoring@v1 draft
roadmap: RM-6
---

## Problem or opportunity

`{{decide: …}}` placeholders that `new-standard` and `new-bundle` write into
`standards/bundle.toml` (a new skill group's description, `bundle.source`)
are neither open items nor release errors, because the frozen placeholder
scope of `standards-architecture@v1` is the standard files only.

## Proposal

Widen the placeholder scan to the string values of `bundle.toml` in
`standards-architecture@v2`, so `sync --check --release` also fails on them.

## Open questions

- Whether other generated files need the same scan.
