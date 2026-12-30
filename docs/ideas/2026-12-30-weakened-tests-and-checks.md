---
title: Weakened tests and checks become visible
status: adopted
recorded: 2026-12-30
source: review of the program Skylos, requested by the owner
roadmap: RM-79, RM-80
---

## Problem or opportunity

- `GIT-076` asks for a second approval when a change weakens a test or a check, but nothing
  finds the place. A branch could even switch off a check in `[checks]` and get its own
  proof accepted.
- `VER-029` asks for a test after each defect, but not that somebody has seen it fail.
- Nothing asks an author to remove the code that a change makes unused.

## Proposal

Four additions, after a trial of [Skylos](https://github.com/duriantaco/skylos) 5.14.0 on a copy
of this repository. Skylos itself is not used: it brings more than 70 packages, and much of it
expects a CI service.

1. `change-review` lists the tests and checks that a change touches, with a small program of our
   own, in all supported languages from the start (RM-79).
2. `check-plan` compares the settings with those of the target branch (RM-79).
3. The test of a fix is shown to fail without the fix (RM-80).
4. A change removes what it makes unused (RM-80).

## Decision

The owner adopted all four on 2026-12-30.

## Open questions

- How many places does a review meet on average, and how often is the answer not `harmless`?
  The success criteria of `standards-change-review@v2` ask for it after ten reviews.
- Which tool finds unused code in each language? Only after a trial.
