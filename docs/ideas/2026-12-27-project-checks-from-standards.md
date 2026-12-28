---
title: Project checks built from the standards
status: adopted
recorded: 2026-12-27
source: the owner, in a conversation about checks that do not depend on an agent
roadmap: RM-71
---

## Problem or opportunity

An agent may overlook a rule that stands only in text. A check that runs as a program
finds the same violation every time, whatever the model and whatever `AGENTS.md` says.
`ABL-025`, `ABL-026`, and `ARC-070` already ask for such checks, but no skill says how an
agent builds them for the standards and settings of one project.

An estimate of all 1,472 rules of v5.2.0, made by one agent in one pass: 95 state no
duty of their own. Of the other 1,377, a program can decide 501 (36%) alone and a part
of 578 (42%); 298 (22%) need judgment. Agent conduct is hardly checkable, while language
rules, specifications, and Git rules mostly are.

## Proposal

A skill reads `standards.toml`, the rules that apply, and the exceptions, and leads an
agent from there to the checks of the project:

1. Rules that are the same in every repository go into `standards.py`, once for all.
2. Tools that the language guides name, such as Ruff, are configured.
3. For the rest, the agent writes a small check of its own that fits the project and adds
   no dependency, instead of installing a further tool.
4. Compilers, type checkers, browsers, vulnerability data, and secret scanners are not
   rebuilt.

Each check names its rule ID, has at least one example that breaks the rule and one that
keeps it, and fails when it checked nothing (`VER-045`). A list shows for each rule that
applies whether it is checked fully, partly, or by a reviewer, so that a green run does
not claim more than it proves.

## Trial of 2026-12-28

One agent wrote a check for `ARC-008` (Hexagonal Architecture), `ARC-009`, `ARC-016`,
`ARC-027`, `LNG-012`, and `SEC-009` and ran it on a local copy of processkit. Nothing was
committed there. The check uses only the Python standard library and reads 194 files in
under a second.

- It found all ten violations that were planted one at a time.
- It reports 41 findings: none for `ARC-008`, `ARC-016`, and `SEC-009`, one borderline
  case for `ARC-009`, 8 suppressions without a reason, and 32 exception handlers without
  a comment. None is a proven defect.
- The 32 depend on how strictly the agent read `ARC-027`: some handlers give their reason
  in the docstring, which the check does not see.
- processkit already tests its architecture with code of its own. That test missed a
  planted relative import and a planted dynamic import of an adapter.

Three steps follow for the skill: look for the checks that a project already has and test
them with planted violations, write down how each rule is read before the check is
written, and go through the first findings before the check may block a merge.

## Decision

The owner chose on 2026-12-28 to try the checks locally first, so `VER-002` stays, and
after the trial to build the skill. It is a skill of its own, `s-project-checks`.

## Open questions

- Does each rule carry a mark in the standards that says how far a program can check it?
