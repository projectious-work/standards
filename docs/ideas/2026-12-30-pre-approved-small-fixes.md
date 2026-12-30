---
title: Small fixes can be merged without a question
status: adopted
recorded: 2026-12-30
source: request of the owner after frequent merge questions in a theme repository
roadmap: RM-81
---

## Problem or opportunity

- In mode `pre-approved`, an agent may merge documentation, tests, formatting, and patch updates
  without a question. A small correction with a test still needs the owner each time.
- The owner finds these questions too frequent, because there is nothing to decide in them.

## Proposal

One more class for `approval.pre_approved`: `small-fix`, the correction of one defect with a test
that fails without the fix. Releases, features, changed behavior, and accepted risks still go to
the owner.

## Decision

The owner chose on 2026-12-30 to add the class. The limit of 50 changed lines is a proposal of
the author, for the owner to confirm with the merge.

## Open questions

- Does the limit of 50 lines fit? Look at it again after ten merges in this class.
