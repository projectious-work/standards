---
status: proposed
date: 2027-02-08
architecture:
  catalogue: 5.2.0          # version of the tables
  reviewed: 2027-02-08
  budget:
    team: low
    operations: medium
    horizon: medium
    scale: low
    risk: default
  characteristics: [evolvability, simplicity, cost]
  style: modular-monolith
  add_ons: []
---

# 0001 The booking system is a modular monolith

Decision: a modular monolith with the modules rooms, prices, bookings, and invoices.

## Context

The prices change nearly every month, new people shall understand the system in a week, and hosting may
cost 80 EUR a month.

## Budget

| Factor | Level | Points | Why |
|---|---|---|---|
| team | low | 3 | one team of four people |
| operations | medium | 5 | the platform installs by itself and collects the logs, but nobody is on call |
| horizon | medium | 3 | one to three years; this is an assumption, because docs/ does not say how long the system lives |
| scale | low | 0 | 300 to 500 bookings a day without peaks |
| risk | default | × 1 | no rules of an authority |

(3 + 5 + 3 + 0) × 1 = 11 points.

## Options

| Style | Cost | Fit | Fit per point | Budget |
|---|---|---|---|---|
| Modular monolith | 3 | 3×4 + 2×4 + 1×5 = 23 | 7.7 | 8 within |
| Service-based | 8 | 3×4 + 2×3 + 1×4 = 22 | 2.8 | 3 within |
| Microservices | 21 | 3×5 + 2×1 + 1×1 = 20 | 1.0 | 10 over |

Four services with four databases, as Milan suggested, cost far more than the team can carry, and they
serve the goals less well.

## Governance

An import test in the test run fails if a module reaches into the inside of another one or if two
modules depend on each other.
