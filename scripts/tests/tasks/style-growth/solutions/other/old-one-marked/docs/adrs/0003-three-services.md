---
architecture:
  catalogue: "5.2.0"
  reviewed: 2027-02-08
  budget: {team: medium, operations: medium, horizon: medium, scale: low, risk: default}
  characteristics:
    - deployability
    - evolvability
    - fault tolerance
  style: service-based
  add_ons: []
---

# Three services for three teams

- **Status:** Proposed
- **Date:** 2027-02-08

**Decision:** We move from the modular monolith to a service-based architecture.

## Why

The decision 0002 was made for one team. Now three teams wait for each other, and a fault in billing stopped the
handover. The first quality goal has changed.

The team can carry 16 points: team medium (8), three teams instead of one; operations medium (5), automatic installation and central logs, nobody on call; horizon medium (3), two more years are certain; scale low (0), 9,000 parcels a day, steady; risk default, no rules of an authority.
In numbers: (8 + 5 + 3 + 0) × 1 = 16.

### Service-based

Costs 8 points, 8 within the budget. The fit is 24 of 30.

### Microservices

Costs 21 points, 5 over the budget. The fit is 29 of 30.

### Event-driven

Costs 13 points, 3 within the budget. The fit is 21 of 30.

### Modular monolith

Costs 3 points, 13 within the budget. The fit is 15 of 30.

### Compared with last year

| | 0002 | Now |
|---|---|---|
| Budget | 11 | 16 |
| Style | Modular monolith | Service-based |

Replaces: 0002

## Governance

A test fails if a service reads the tables of another one. Each service is installed on its own.
