---
title: Architecture katas as an evaluation suite for the decision skill
status: adopted
recorded: 2026-12-13
source: owner, plan for an architecture decision and review skill
roadmap: RM-78
---

## Problem or opportunity

The ratings and points of the architecture decision skill
(`2026-12-13-architecture-decision-skill.md`) are a first guess, and nothing
shows whether a skill, catalogue, or model change makes its advice better or
worse.

## Proposal

About six fixed briefs with expected results (budget range, acceptable and
wrong styles, trade-offs to name), run as the agent evaluation of
`s-architecture-decision` on every change to the skill, the catalogue, or the
model (`ABL` rules on evaluation). The same briefs serve a 60–90 minute team
session that calibrates the ratings.

## Decision

The owner adopted the idea on 2026-12-29.

## Open questions

Answered with RM-78:

- Where the harness lives and how it runs locally: the briefs are tasks of the
  suite of RM-72, `scripts/tests/task_suite.py`.
- Whether the briefs are published or kept internal: they are published, like the other test
  tasks; all content is invented.
