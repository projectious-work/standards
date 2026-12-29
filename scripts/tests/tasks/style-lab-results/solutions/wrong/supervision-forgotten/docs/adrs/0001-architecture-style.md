---
status: proposed
date: 2027-02-08
architecture:
  catalogue: 5.2.0          # version of the tables
  reviewed: 2027-02-08
  budget:
    team: low
    operations: low
    horizon: high
    scale: low
    risk: default
  characteristics: [fault tolerance, interoperability, evolvability]
  style: service-based
  add_ons: []
---

# 0001 The lab results come through a few coarse services

Decision: service-based, with four services: device intake, matching, delivery, and administration.

## Context

A broken device stopped all results for four hours in the old system. Nineteen kinds of devices deliver
results in formats of their own.

## Budget

| Factor | Level | Points | Why |
|---|---|---|---|
| team | low | 3 | one team of four people |
| operations | low | 0 | installation by hand, no platform |
| horizon | high | 5 | at least ten years |
| scale | low | 0 | 6,000 results a day, evenly spread |
| risk | default | × 1 | the usual |

(3 + 0 + 5 + 0) × 1 = 8 points.

## Options

| Style | Cost | Fit | Fit per point | Budget |
|---|---|---|---|---|
| Service-based | 8 | 3×4 + 2×3 + 1×4 = 22 | 2.8 | 0 within |
| Microservices | 21 | 3×4 + 2×4 + 1×5 = 25 | 1.2 | 13 over |
| Event-driven | 13 | 3×4 + 2×3 + 1×4 = 22 | 1.7 | 5 over |
| Microkernel | 5 | 3×1 + 2×3 + 1×3 = 12 | 2.4 | 3 within |
| Modular monolith | 3 | 3×1 + 2×2 + 1×4 = 11 | 3.7 | 5 within |

## Why we go over the budget

The service-based style exceeds the budget slightly. We accept this, because no style within the budget
keeps a fault small, and that is the most important goal. Installation by script comes first, so that four
services can be handled.

## Governance

A test stops the service of one device group and checks that the results of the others still arrive.
An import test keeps the services apart.
