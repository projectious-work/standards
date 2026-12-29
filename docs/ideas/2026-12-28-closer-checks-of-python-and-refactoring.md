---
title: Closer checks of Python code and refactorings
status: adopted
recorded: 2026-12-28
source: review of two articles by Real Python, requested by the owner
roadmap: RM-73
---

## Problem or opportunity

- The starting rules of Ruff do not report deeply nested code, times without a time zone,
  or the import of a library that the Python guide avoids.
- An agent can get a refactoring green by adapting a test. `WRK-003` forbids to weaken a
  test, but nothing asks for proof that the tests stayed the same.
- `REF-004` names *Code Smells*, but not those that are typical of agent-written code.

## Proposal

Additions to the Python guide, the refactoring standard, and the review of a code change,
all as recommendations. The ideas come from
[How to Set Up a Python Project for Agentic Coding](https://realpython.com/python-project-for-agentic-coding/)
and [AI refactoring in Python](https://realpython.com/ai-refactor-python/). The contents
of a Python template go to RM-69.

## Decision

The owner adopted the idea on 2026-12-28.

## Open questions

- Which counterparts do the guides for TypeScript, Go, and Rust need? Answered by RM-76.
- Does the list of smells lead to better reviews? `ABL-056` says how to measure it.
