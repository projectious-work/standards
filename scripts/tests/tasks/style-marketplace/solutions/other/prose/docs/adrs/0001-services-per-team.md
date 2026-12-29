---
architecture:
  catalogue: "5.2.0"
  reviewed: 2027-02-08
  budget: {team: high, operations: high, horizon: high, scale: high, risk: default}
  characteristics:
    - deployability
    - scalability
    - elasticity
  style: microservices
  add_ons: []
---

# Every team owns its services

- **Status:** Proposed
- **Date:** 2027-02-08

**Decision:** Microservices

## Why

Six teams want to ship several times a day without waiting for each other, the orders double each year, and
television shows bring sudden peaks.

The team can carry 34 points: team high (13), six teams; operations high (8), cluster, automatic installation, tracing, alerts, and people on call; horizon high (5), at least eight years; scale high (8), a hundred times the usual visitors within minutes; risk default, no special supervision.
In numbers: (13 + 8 + 5 + 8) × 1 = 34.

### Microservices

Costs 21 points, 13 within the budget. The fit is 30 of 30.

### Modular monolith

Costs 3 points, 31 within the budget. The fit is 9 of 30.

## Governance

The pipeline of each service runs its tests and installs it independently of all others. The platform group
reviews every quarter whether two services had to be released together.
