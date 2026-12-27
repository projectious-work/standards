---
title: Project checks built from the standards
status: open
recorded: 2026-12-27
source: the owner, in a conversation about checks that do not depend on an agent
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

## Open questions

- Do the checks run in the local gate, or does `VER-002`, which rules out CI, change?
- Does each rule carry a mark in the standards that says how far a program can check it?
- Which project is the first trial?
