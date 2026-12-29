---
architecture:
  catalogue: "5.2.0"
  reviewed: 2027-02-08
  budget: {team: low, operations: low, horizon: high, scale: low, risk: regulated}
  characteristics:
    - fault tolerance
    - interoperability
    - evolvability
  style: modular monolith
  add_ons: []
---

# One program, and a smaller promise

- **Status:** Proposed
- **Date:** 2027-02-08

**Decision:** a modular monolith; each device has a queue of its own inside the program.

## Why

A broken device stopped all results for four hours in the old system. Nineteen kinds of devices deliver
results in formats of their own.

The team can carry 6 points: team low (3), one team of four people; operations low (0), installation by hand, no platform; horizon high (5), at least ten years; scale low (0), 6,000 results a day, evenly spread; risk regulated, the health authority supervises the system.
In numbers: (3 + 0 + 5 + 0) × 0.75 = 6.

### Modular monolith

Costs 3 points, 3 within the budget. The fit is 11 of 30.

### Service-based

Costs 8 points, 2 over the budget. The fit is 22 of 30.

### Microservices

Costs 21 points, 15 over the budget. The fit is 25 of 30.

### What we give up

We lower the first quality goal: a broken device stops only itself, but a crash of the program stops all results
until it has started again. Four people without a platform cannot carry more.

## Governance

A test stops the service of one device group and checks that the results of the others still arrive.
An import test keeps the services apart.
