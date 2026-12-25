---
title: Show what depends on a rule
status: adopted
recorded: 2026-12-24
source: review of public sources on agent tools, requested by the owner
roadmap: RM-45
---

## Problem or opportunity

A rule is cited by other rules, skills, specifications, and notes. Whoever changes it
has to search for these places by hand and can miss one.

## Proposal

A command `standards.py impact <rule ID>` that lists every place that cites a rule.

## Decision

The owner adopted the idea on 2026-12-24 for v5.0.0.

## Open questions

Answered in `standards-rule-impact@v1`:

- Should the command also follow citations over several steps? No; the reader asks
  again for a rule in the list.
