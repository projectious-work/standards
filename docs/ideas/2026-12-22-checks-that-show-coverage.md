---
title: Checks and evaluations that show what they really covered
status: adopted
recorded: 2026-12-22
source: portfolio coordination, issue 66 (proposals S1, S2, and S5)
roadmap: RM-12
---

## Problem or opportunity

Three rules let a result look better than it is:

- `VER-001` treats an unexpected skip as a failure, but says nothing about a
  gate that ran and selected nothing, such as after a wrong test filter.
- `ABL-037` asks for evaluation cases that were not used during design, but not
  that the agent is unable to read their answers.
- `SEC-001` asks for boundaries and failure paths, but not which protections
  exist today and which are only planned.

## Proposal

- A required gate reports how many items it selected; zero is a failure unless
  a reason is recorded (`VER-045`).
- Answers and graders lie outside the environment of an agent under evaluation,
  each attempt starts fresh, and the grader checks the resulting state
  (`ABL-044`).
- Each protection in the security model is marked met, partly met, planned, or
  out of scope, with evidence for "met" (`SEC-037`).

All three start as SHOULD, so that no product must act on a minor release.

## Open questions

- Should they become MUST in the next major release?
- Can `standards.py` check that a gate reports its count?
