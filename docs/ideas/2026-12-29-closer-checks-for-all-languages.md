---
title: Closer checks for all languages and for YAML and Markdown
status: adopted
recorded: 2026-12-29
source: open question of RM-73, extended by the owner
roadmap: RM-76
---

## Problem or opportunity

- RM-73 limits nesting and reports avoided libraries and times without a zone, but only in
  Python.
- Several guides have rules that a tool could check, while only the review does.
- YAML and Markdown have no guide, although systems are deployed from YAML files.

## Proposal

Carry the checks of RM-73 over to the other guides where an established, free tool does it
reliably, prefer settings of tools that a guide already names, and add guides only for
formats where a light tool finds real mistakes.

## Decision

The owner adopted the idea on 2026-12-29 and asked for further languages and formats.

## Open questions

- Do the closer checks lead to better code of agents? `ABL-056` says how to measure it.
- Is a linter for Zig established once Zig reaches 1.0?
