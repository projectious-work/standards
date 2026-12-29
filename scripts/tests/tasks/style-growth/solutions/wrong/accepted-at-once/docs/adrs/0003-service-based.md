---
status: accepted
date: 2027-02-08
architecture:
  catalogue: 5.2.0          # version of the tables
  reviewed: 2027-02-08
  budget:
    team: medium
    operations: medium
    horizon: medium
    scale: low
    risk: default
  characteristics: [deployability, evolvability, fault tolerance]
  style: service-based
  add_ons: []
---

# 0003 The parcel desk is split into services

Decision: service-based, with the services shops, storage, and billing.

## Context

The decision 0002 was made for one team. Now three teams wait for each other, and a fault in billing stopped the
handover. The first quality goal has changed.

## Budget

| Factor | Level | Points | Why |
|---|---|---|---|
| team | medium | 8 | three teams instead of one |
| operations | medium | 5 | automatic installation and central logs, nobody on call |
| horizon | medium | 3 | two more years are certain |
| scale | low | 0 | 9,000 parcels a day, steady |
| risk | default | × 1 | no rules of an authority |

(8 + 5 + 3 + 0) × 1 = 16 points.

## Options

| Style | Cost | Fit | Fit per point | Budget |
|---|---|---|---|---|
| Service-based | 8 | 3×4 + 2×4 + 1×4 = 24 | 3.0 | 8 within |
| Microservices | 21 | 3×5 + 2×5 + 1×4 = 29 | 1.4 | 5 over |
| Event-driven | 13 | 3×3 + 2×4 + 1×4 = 21 | 1.6 | 3 within |
| Modular monolith | 3 | 3×2 + 2×4 + 1×1 = 15 | 5.0 | 13 within |

## What has changed since 0002

The budget rises from 11 to 16 points, because the team factor went from low to medium. The goals easy to
understand and cheap are no longer among the first three. This decision supersedes
[0002](0002-architecture-style.md) as soon as it is accepted.

Microservices fit better, but cost 5 points more than we can carry.

## Governance

A test fails if a service reads the tables of another one. Each service is installed on its own.
