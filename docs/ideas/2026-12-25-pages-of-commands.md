---
title: Git graph and model charts follow the rules for HTML pages
status: adopted
recorded: 2026-12-25
source: owner's request, check of all results against the new standard (RM-49)
roadmap: RM-51
---

## Problem or opportunity

Two commands write pages that are older than the standard for HTML result pages and meet
it only in part (dev note of RM-49):

- **Git graph:** on a phone the subject of a commit is cut after about eight characters,
  text has 12 to 14 pixels, and the marks are explained in words only.
- **Model charts:** the title is a question, and the table of contents fills the first
  screen.
- **Both** carry their own colors, so a company cannot give them its look.

## Proposal

Both pages follow `HTM-011` to `HTM-027` and take the theme that the repository names.
The git graph shows a commit on two lines on a phone, explains its marks by a drawing,
and uses at most three colors for lines.

It starts after the release of v5.0.0 and after two other changes: the setting that names
the theme (RM-47) and the commits behind squash merges in the git graph (RM-39).

## Decision

The owner saw a sample of the git graph and chose on 2026-12-25 to change both pages
after v5.0.0.
