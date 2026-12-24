---
title: Failing checks are repaired instead of approved
status: adopted
recorded: 2026-12-22
source: owner decisions of 2026-12-22 in issue 66
roadmap: RM-15
---

## Problem or opportunity

- `GIT-058` sent every change with a failing or skipped required check to a
  person. Automation does not merge such a change anyway, so the owner had
  nothing useful to approve.
- `GIT-058` also listed classes of risky changes that need a person in every
  mode. The owner wants this only for deletions and releases.

## Proposal

- A failing check is a repair job. After two failed repair attempts the change
  is parked with a ticket (`GIT-075`, `BUD-021`).
- Changes that fail for the same outside cause share one ticket, and the owner
  gets one summary (`BUD-022`, `BUD-023`).
- Weakening a check is not a repair and needs a second model (`GIT-076`).
- Only deletions and releases need a person in every mode (`GIT-074`).

## Open questions

- Is two the right number of repair attempts? It is a starting value, not a
  measured one.
