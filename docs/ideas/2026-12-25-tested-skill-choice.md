---
title: Test the choice of skills and the graders
status: adopted
recorded: 2026-12-25
source: review of the public repository ui-ux-pro-max-skill, requested by the owner; ml-flito for the graders
roadmap: RM-52
---

## Problem or opportunity

An agent finds a skill only through its description. The checks count the words of
the descriptions, but nothing shows whether an agent still finds the right skill after
one changes. A project with a similar catalog had green tests while 37 of 122 search
words found nothing. A broken grader has the same effect: it gives every result nearly
the same score, and nobody notices.

## Proposal

Sample tasks with the expected skill (`ABL-054`), and control cases for graders
(`ABL-055`).

## Decision

The owner adopted the idea on 2026-12-25 for v5.1.0.

## Open questions

- Which models and how many runs are needed for a stable result?
