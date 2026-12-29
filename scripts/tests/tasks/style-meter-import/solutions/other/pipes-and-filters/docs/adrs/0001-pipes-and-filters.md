---
architecture:
  catalogue: "5.2.0"
  reviewed: 2027-02-08
  budget: {team: low, operations: low, horizon: high, scale: low, risk: default}
  characteristics:
    - testability
    - cost
    - simplicity
  style: pipeline
  add_ons: []
---

# Steps in a row

- **Status:** Proposed
- **Date:** 2027-02-08

**Decision:** Pipes and filters instead of events: one program with six filters.

## Why

One file comes in at night, passes through fixed steps, and ends in one table. Nobody works with the program.

The team can carry 8 points: team low (3), two people; operations low (0), new versions are copied by hand; horizon high (5), twelve years; scale low (0), the same amount every night; risk default, no supervision.
In numbers: (3 + 0 + 5 + 0) × 1 = 8.

### Pipeline (pipes and filters)

Costs 3 points, 5 within the budget. The fit is 26 of 30.

### Event-driven

Costs 13 points, 5 over the budget. The fit is 13 of 30.

## Governance

A test for each step runs without a database. An import test fails if one step uses another one.
