---
status: superseded by 0003
date: 2026-02-17
architecture:
  catalogue: 5.2.0
  reviewed: 2026-02-17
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

# 0002 The parcel desk is a modular monolith

## Context

One team with five people, a platform that installs by itself, a contract for three years, and a low,
steady load: a budget of 3 + 5 + 3 + 0 = 11 points.

## Decision

A modular monolith with the modules intake, storage, handover, and billing. It costs 3 points and
has a fit of 25. A service-based split costs 8 points and has a fit of 22.

## Governance

A test fails if a module imports the inside of another one.
