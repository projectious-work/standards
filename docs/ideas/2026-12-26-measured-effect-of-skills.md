---
title: Measure whether a skill helps
status: adopted
recorded: 2026-12-26
source: reviews of the public repositories ecc and ponytail, requested by the owner
roadmap: RM-64
---

## Problem or opportunity

`ABL-054` tests whether a model picks the right skill from a list. It does not show
whether an agent loads the skill by itself during real work, or whether the result gets
better.

## Proposal

Two rules (`ABL-056`, `ABL-057`): the same tasks with and without the skill, a hidden
grader, tasks that can fail, and a consequence when nothing improves.

## Decision

The owner adopted the idea on 2026-12-26 for v5.1.0.

## Open questions

- Which of our skills are worth the cost of a measurement?
- Would skill groups as a further level save always-on words without more wrong choices?
