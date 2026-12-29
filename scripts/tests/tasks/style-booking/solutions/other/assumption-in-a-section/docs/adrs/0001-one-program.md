---
architecture:
  catalogue: "5.2.0"
  reviewed: 2027-02-08
  budget: {team: low, operations: medium, horizon: high, scale: low, risk: default}
  characteristics:
    - evolvability
    - simplicity
    - cost
  style: modular monolith
  add_ons: []
---

# One program with four modules

- **Status:** Proposed
- **Date:** 2027-02-08

**Decision:** We build a modular monolith, not microservices.

## Why

The prices change nearly every month, new people shall understand the system in a week, and hosting may
cost 80 EUR a month.

The team can carry 13 points: team low (3), one team of four people; operations medium (5), the platform installs by itself and collects the logs, but nobody is on call; horizon high (5), long use; scale low (0), 300 to 500 bookings a day without peaks; risk default, no rules of an authority.
In numbers: (3 + 5 + 5 + 0) × 1 = 13.

### Modular monolith

Costs 3 points, 10 within the budget. The fit is 25 of 30.

### Service-based

Costs 8 points, 5 within the budget. The fit is 22 of 30.

### Microservices

Costs 21 points, 8 over the budget. The fit is 18 of 30.

### Assumptions

We expect to use the system for five years or more. A shorter horizon would not change the result.

## Governance

An import test in the test run fails if a module reaches into the inside of another one or if two
modules depend on each other.
