---
title: Earlier models as marks beside the quality axis
status: adopted
recorded: 2026-12-26
source: owner, project chat of 2026-12-26
roadmap: RM-61
---

## Problem or opportunity

The price view shows that a new model is cheap for its quality, but a number from 0 to
100 does not say what this quality means. The owner asked whether such a model is about
as good as an earlier Opus.

## Proposal

Show earlier Opus, Sonnet, and GPT models left of the quality axis, only for comparison.
It needs `standards-model-routing@v5`.

## Decision

The owner saw an example with published scores and adopted the idea on 2026-12-26 for
v5.1.0, with names left of the axis and dotted lines.

## Open questions

- The chart for all task types has no marks as long as no earlier model has a score in
  every benchmark in use.
