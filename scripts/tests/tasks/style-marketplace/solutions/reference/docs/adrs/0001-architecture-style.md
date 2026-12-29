---
status: proposed
date: 2027-02-08
architecture:
  catalogue: 5.2.0          # version of the tables
  reviewed: 2027-02-08
  budget:
    team: high
    operations: high
    horizon: high
    scale: high
    risk: default
  characteristics: [deployability, scalability, elasticity]
  style: microservices
  add_ons: []
---

# 0001 The marketplace consists of microservices

Decision: microservices, one or a few for each of the six areas, each with a database of its own.

## Context

Six teams want to ship several times a day without waiting for each other, the orders double each year, and
television shows bring sudden peaks.

## Budget

| Factor | Level | Points | Why |
|---|---|---|---|
| team | high | 13 | six teams |
| operations | high | 8 | cluster, automatic installation, tracing, alerts, and people on call |
| horizon | high | 5 | at least eight years |
| scale | high | 8 | a hundred times the usual visitors within minutes |
| risk | default | × 1 | no special supervision |

(13 + 8 + 5 + 8) × 1 = 34 points.

## Options

| Style | Cost | Fit | Fit per point | Budget |
|---|---|---|---|---|
| Microservices | 21 | 3×5 + 2×5 + 1×5 = 30 | 1.4 | 13 within |
| Space-based | 21 | 3×3 + 2×5 + 1×5 = 24 | 1.1 | 13 within |
| Event-driven | 13 | 3×3 + 2×5 + 1×3 = 22 | 1.7 | 21 within |
| Service-based | 8 | 3×4 + 2×3 + 1×2 = 20 | 2.5 | 26 within |
| Modular monolith | 3 | 3×2 + 2×1 + 1×1 = 9 | 3.0 | 31 within |

One single installation is simpler and much cheaper, but six teams would wait for each other, and search could
not grow alone. We pay with more work for operation and with data that agree only after a moment.

## Governance

- A check in the build fails if a service reads the database of another one.
- Each service is installed on its own; a contract test replaces the common release.
