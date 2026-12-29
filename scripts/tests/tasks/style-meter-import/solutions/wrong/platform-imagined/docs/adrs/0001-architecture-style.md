---
status: proposed
date: 2027-02-08
architecture:
  catalogue: 5.2.0          # version of the tables
  reviewed: 2027-02-08
  budget:
    team: low
    operations: medium
    horizon: high
    scale: low
    risk: default
  characteristics: [testability, cost, simplicity]
  style: pipeline
  add_ons: []
---

# 0001 The meter import is a pipeline

Decision: a pipeline in one process: read, check, convert, sort out, match, write.

## Context

One file comes in at night, passes through fixed steps, and ends in one table. Nobody works with the program.

## Budget

| Factor | Level | Points | Why |
|---|---|---|---|
| team | low | 3 | two people |
| operations | medium | 5 | installation by a script |
| horizon | high | 5 | twelve years |
| scale | low | 0 | the same amount every night |
| risk | default | × 1 | no supervision |

(3 + 5 + 5 + 0) × 1 = 13 points.

## Options

| Style | Cost | Fit | Fit per point | Budget |
|---|---|---|---|---|
| Pipeline (pipes and filters) | 3 | 3×4 + 2×5 + 1×4 = 26 | 8.7 | 10 within |
| Modular monolith | 3 | 3×3 + 2×5 + 1×4 = 23 | 7.7 | 10 within |
| Layered | 2 | 3×2 + 2×5 + 1×5 = 21 | 10.5 | 11 within |
| Event-driven | 13 | 3×2 + 2×3 + 1×1 = 13 | 1.0 | 0 within |

Events over a message broker, as Ines suggested, are not needed: there is no plan for real time, and nobody
would look after the broker.

## Governance

A test for each step runs without a database. An import test fails if one step uses another one.
