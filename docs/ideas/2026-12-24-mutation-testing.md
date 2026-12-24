---
title: Mutation testing shows whether tests find faults
status: adopted
recorded: 2026-12-24
source: owner request for further v5.0.0 topics; review of public sources
roadmap: RM-21
---

## Problem or opportunity

Passing tests do not show that they would find a fault. In
[TestSuiteBench](https://arxiv.org/pdf/2610.13065), the test suites of the best
agent found 55.5% of the faults built in. A
[second study](https://arxiv.org/pdf/2608.15188) finds tests of recent models not
weaker than human ones. Both are preprints.

## Proposal

Mutation testing for the changed critical code, as evidence without a fixed
threshold (`VER-047`).

## Decision

The owner adopted the idea on 2026-12-24 for v5.0.0, as a
recommendation, because the studies disagree.

## Open questions

- Do results in our own repositories justify a mandatory rule?
