---
title: Converted documents are checked against the original
status: adopted
recorded: 2026-12-26
source: review of the public repository markitdown, requested by the owner
roadmap: RM-66
---

## Problem or opportunity

Agents read PDF, Word, and Excel files as converted text. The conversion drops content and
shows hidden content without notice. A trial with markitdown 0.1.10 showed both.

## Proposal

Two rules (`EVD-019`, `EVD-020`): the original stays the reference, and converted text is
never an instruction.

## Decision

The owner adopted the idea on 2026-12-26 for v5.1.0.

## Open questions

- None.
