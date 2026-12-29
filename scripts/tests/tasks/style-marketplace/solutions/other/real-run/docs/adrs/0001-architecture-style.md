---
status: proposed
date: 2026-12-29
architecture:
  catalogue: unreleased-a5ed21efcdf3
  reviewed: 2026-12-29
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

# 1. Architecture style of the marketplace

Decision: microservices, one service with its own database for each of the six areas.

## Status

Proposed on 2026-12-29. It becomes binding when the owner accepts it.

## Context

Six teams of six to eight people build the new marketplace. Each team owns one area and its data:
catalogue, search, basket, payment, shipping, or reviews. The quality goals come from
[architecture.md](../architecture.md), the facts about teams and platform from
[organisation.md](../organisation.md).

| Quality goal, most important first | Characteristic | Weight |
|---|---|---|
| Teams ship on their own, several times a day | deployability | 3 |
| Orders double every year; each area grows separately | scalability | 2 |
| A hundred times the visitors within two minutes | elasticity | 1 |

Slower orders (up to one second) and higher operating costs are accepted.

### Complexity budget

The budget is the company's estimate of how much structural complexity these teams can carry
(`ASD-009`). It is advice, not a limit.

| Factor | Level | Points | Source |
|---|---|---|---|
| Team | high | 13 | six teams |
| Operations | high | 8 | container cluster, automatic installation, logs, tracing, alerts, on-call |
| Horizon | high | 5 | at least eight years |
| Scale | high | 8 | peaks of 100 times |
| Risk | default | × 1.0 | no special supervision; an outside provider does payment |

Budget: (13 + 8 + 5 + 8) × 1.0 = **34 points**.

## Options

Fit is 3 × deployability + 2 × scalability + 1 × elasticity, 30 at most. The ratings and points are
company estimates (`ASD-007`, `ASD-008`). Every area has its own data, so a style that does not
already include or price a database per service carries the add-on of 3 points.

| Style | Cost | Fit | Fit per point | Under budget by |
|---|---|---|---|---|
| **Microservices** | 21 | 3×5 + 2×5 + 5 = **30** | 1.43 | 13 |
| Space-based | 21 + 3 = 24 | 3×3 + 2×5 + 5 = 24 | 1.00 | 10 |
| Event-driven | 13 + 3 = 16 | 3×3 + 2×5 + 3 = 22 | 1.38 | 18 |
| Service-based | 8 + 3 = 11 | 3×4 + 2×3 + 2 = 20 | 1.82 | 23 |
| Microkernel | 5 + 3 = 8 | 3×3 + 2×1 + 1 = 12 | 1.50 | 26 |
| Service-oriented | 21 + 3 = 24 | 3×1 + 2×3 + 3 = 12 | 0.50 | 10 |
| Pipeline | 3 + 3 = 6 | 3×2 + 2×2 + 1 = 11 | 1.83 | 28 |
| Simulation core | 5 + 3 = 8 | 3×2 + 2×2 + 1 = 11 | 1.38 | 26 |
| Modular monolith | 3 + 3 = 6 | 3×2 + 2×1 + 1 = 9 | 1.50 | 28 |
| Layered | 2 + 3 = 5 | 3×1 + 2×1 + 1 = 6 | 1.20 | 29 |

Microservices have the best fit and stay within the budget.

## Reasons

1. **Teams ship on their own.** With one service per area, a team tests, installs, and takes back
   its version without the other five.
2. **Areas grow separately.** Search can run on many machines while reviews runs on few.
3. **Peaks stay where they arise.** The areas that visitors hit first can be enlarged alone, and an
   overloaded area need not take the others down.
4. **The price is affordable here.** The platform already provides what this style needs in daily
   operation, every team has somebody on call, and the higher operating cost is accepted.

### Why not one single installation

It is simpler, and that argument is right: one program is easier to test as a whole, cheaper to
run, and needs no calls over the network. It would be the better choice for one team or steady
load. Here all six teams would share each installation, so a fault in one area holds up or takes
back the changes of the others, and the whole program would have to grow with search. That misses
the first two goals.

### Why not a few coarse services

Service-based is the closest cheaper alternative and gives the most fit for its cost among the
distributed styles. With several areas in one service, teams would again share installations; with a
shared database, they would have to agree on table changes. Splitting it far enough to avoid both
leads to the style chosen here.

## Consequences

- Each team starts with exactly one service and one database. A further service, database, or
  message broker needs its own decision (`ASD-004`).
- Services reach each other's data only through published interfaces. These stay compatible with
  the previous version, because the services are never installed together.
- An order crosses several services, so there is no shared transaction. Steps must be safe to
  repeat, and a failed step must be undone by a counter-step. This is the largest added effort.
- Every call to another service needs a time limit and a planned answer for its failure.
- New machines may start too slowly for a peak that comes within two minutes. Spare capacity,
  caching, and shedding load are therefore needed as well; the style alone does not meet goal 3.
- Testing across services and finding faults become harder than in one program.

### Open points

- **Who owns an order?** None of the six areas is named as the owner of the order from checkout to
  delivery. This should be settled before the teams start, because basket, payment, and shipping
  all depend on it.
- **Message broker:** left out, as the documents do not ask for one. It would cost 3 points
  (24 in total, still within the budget) and could later uncouple order steps and search updates.

## Governance

None of these checks exists yet, as there is no code. Each team sets them up with its first service.

| Rule | Check |
|---|---|
| Each service has its own database | A check of the deployment configuration fails when two services use the same database or credentials |
| No service imports another's internals | An import check (for example arch-go) in each service's local gate |
| Interfaces stay compatible | Contract tests against the version in production, before each merge |
| Each service is released alone | The pipeline of a service installs only that service; review step: no release waits for another team |
| No long chains of waiting calls | Review of the traces each quarter by the six teams; the limit is set with the first order flow |
| Peaks are taken in | Load test at 100 times the usual visitors, reached within two minutes, before the first launch and then regularly |

Review this decision when the number of teams drops to three or fewer, one of the top three quality
goals changes, a major incident is traced to the style, or by 2027-12-29 at the latest.
