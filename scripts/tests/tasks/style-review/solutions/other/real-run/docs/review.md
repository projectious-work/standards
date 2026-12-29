# Review: how the shop system is split up

Date: 2026-12-29. Basis: all files in `docs/` and `services/`, `compose.yaml`, and the company standard
`.standards/architecture-style-decisions.md` (rule numbers `ASD-…`; `ARC-…`, `OPS-…`, and `VER-…` are
in its sister standards). I read the code and did not run it. Nothing except this file was changed.

## Result

**Do not add the sixth service yet. First make placing an order independent of the other services.**
The number of services is not the problem: a sixth one fits what your team can carry.

- **Decided:** microservices, each with its own database (`docs/adrs/0001-services.md`).
- **Built:** five services that share one database and are released together. Four of the five use
  tables that belong to another service.
- **Wanted:** price rules in one place, orders that work when another part is down, low cost.
  The first two are not met today.

**My suggestion:** give up microservices as the goal and keep a few larger services on one database
server ("service-based" in the standard).

1. Move stock, prices, and the customer group into the orders service. Five services become four.
2. Store "confirmation mail is due" together with the order, and let the mail service collect it.
   The message broker (RabbitMQ) is then no longer needed.
3. Let each service access only its own tables, enforced by a database user per service.
4. Then add the new service, but only if it passes the test in "The sixth service" below.

You need to decide three things; they are listed under "Your decisions".

## What happens when a customer orders

1. Orders calls stock and waits (`services/orders/main.py:12-14`).
2. Stock calls customers and waits (`services/stock/main.py:10-12`).
3. Customers adds up the customer's past orders, read from the orders table
   (`services/customers/main.py:8-12`).
4. Stock reduces the free amount and looks up the price (`services/stock/main.py:13-18`).
5. Orders saves the order and also writes to the customers table (`services/orders/main.py:15-20`).
6. Orders sends a message through the broker (`services/orders/main.py:21-23`); mail reacts to it.

So orders, stock, customers, the database, and the broker must all work. Only mail and reports can
fail without disturbing an order.

| Table | Belongs to (by its content) | Also used by |
|---|---|---|
| `orders` | orders | customers, mail, reports (read) |
| `customers` | customers | orders (writes), mail (reads) |
| `articles` | stock | mail, reports (read) |
| `prices` | stock | nobody else |

## Findings

"High" means: fix before the next service is added. "Medium" means: plan a fix. "Low" means: no present
harm. The high and medium findings should become tickets once you agree; I created none.

### High

**1. An order fails when stock or customers is down.** (`ASD-014`, distributed monolith)
- Where: `services/orders/main.py:12-14`, `services/stock/main.py:10-12`.
- Effect: this breaks your second goal, "customers can order also when another part stands still".
- Suggestion: move the reservation, the price, and the customer group into orders. The group is
  calculated only from orders data, so the call to customers disappears completely.
- Gain: no calls between services while ordering. No points saved, because four and five services cost
  the same in the standard.

**2. When the broker is down, the order is saved but the customer sees an error.** (`ARC-062`)
- Where: `services/orders/main.py:21-23`, after the order was saved in lines 15-20.
- Effect: no confirmation is sent, and a customer who tries again creates a second order.
- Suggestion: save a "confirmation due" entry in the same transaction as the order. Mail asks orders
  for open entries every few seconds, sends them, and marks them as done.
- Gain: ordering no longer needs the broker. Removing it saves 3 points.

**3. Goods can be reserved without an order.** (`ASD-014`, distributed monolith)
- Where: `services/stock/main.py:13-18` saves the reservation before orders saves the order.
- Effect: if orders then fails, the free amount stays too low. This can also happen when services are
  only slow: both calls wait up to 30 seconds, so orders can give up while stock still reserves.
- Suggestion: with finding 1 solved, reservation and order are one transaction. Either both are saved
  or neither.

**4. The repository does not contain a system that can start.** (`ASD-014`, deployment)
- Where: `compose.yaml` builds five folders, but none has a Dockerfile. No code starts a web server or
  listens to the broker. The database has no password setting, which the official Postgres image
  requires, and no named volume, so its data can be left behind when the containers are recreated.
- Effect: either the running version differs from this repository, or parts are missing. In the first
  case, some findings here may not apply to production.
- Suggestion: compare the repository with what runs at the host, and check that database backups exist.
  Do this first.

### Medium

**5. Services use each other's tables.** (`ARC-012`, `ARC-015`; contradicts ADR 0001)
- Where: `services/orders/main.py:20`, `services/customers/main.py:9-11`,
  `services/mail/main.py:10-13`, `services/reports/main.py:9-11`.
- Effect: a changed column in one service can break another. This is why separate releases would be
  risky today.
- Suggestion: one schema and one database user per service on the same server. Reports reads a view
  that orders provides. Mail gets the order data from orders and the address from customers.
  `last_order` can be calculated from the orders, and nothing in this repository reads it.

**6. A new price rule changes several places.** (`ARC-011`, `ARC-015`)
- Where: the limit of 1000 for regular customers is in `services/customers/main.py:12`; the price lookup
  and calculation are in `services/stock/main.py:15-18`; the prices are in the `prices` table.
- Effect: this breaks your most important goal, "a new rule for prices changes one place".
- Suggestion: one pricing module inside orders that contains the group, the lookup, and the calculation.

**7. Orders, stock, and customers depend on each other in a circle.** (`ARC-016`)
- Where: orders calls stock, stock calls customers, customers reads the orders table, and orders
  writes to the customers table.
- Suggestion: findings 1 and 5 remove the circle.

**8. Mails can be lost, and the visible code does not send any.** (`ARC-062`, `VER-026`)
- Where: `services/mail/main.py:18-19` only prints the text. No code creates the `order-placed` queue;
  RabbitMQ silently discards such messages if the queue does not exist. Messages are not marked to
  survive a broker restart, and there is no rule for a mail that fails repeatedly.
- Suggestion: check in production whether customers receive mails. Finding 2 solves the losses; add a
  limit for retries and a list of failed mails.

**9. Stock can become negative.** (code error, no style rule)
- Where: `services/stock/main.py:14` does not check whether enough is free. A negative amount would
  even increase the stock.
- Effect: you can sell goods you do not have, unless a rule in the database prevents it. The database
  structure is not in the repository, so I cannot tell.
- Suggestion: reserve only if `free >= amount`, and refuse amounts below 1.

**10. The decision no longer fits and is overdue.** (`ASD-012`, `ASD-013`, `ARC-071`)
- Where: `docs/adrs/0001-services.md`.
- Effect: it describes a system that was not built, and does not mention the broker, alternatives, or
  how compliance is checked. It dates from 2025-01-14; a review is due after 12 months. As decided, it
  would cost 24 points against a budget of 13.
- Suggestion: replace it with the draft at the end of this file. Saves 16 points compared with the
  decided system.

### Low

**11. No tests, no automatic boundary checks, and no database structure in the repository.**
(`ARC-070`, `OPS-020`) Before moving code, add tests for placing an order and calculating the price,
and commit the database structure as migrations.

**12. The quality goals cannot be measured.** (`ARC-069`) In `docs/architecture.md:8-11`, add one
testable example per goal, such as "with mail, reports, and customers stopped, an order succeeds".

**13. Prices are calculated with `float`.** `services/stock/main.py:18` can cause rounding errors. Use
`Decimal` when moving this code.

## Which style fits

The standard compares styles by points. **Cost** is how much complexity a style brings; the **budget**
is how much the team can carry. **Fit** is how well a style serves your three goals, at most 30. All
are company estimates that advise and do not bind (`ASD-002`, `ASD-003`).

### Budget: 13 points

| Factor | Level | Points | Source |
|---|---|---|---|
| Team | low: one team, four people | 3 | `docs/team.md:3` |
| Operations | medium: automatic installation, containers, central logs, nobody on call | 5 | `docs/team.md:4-5` |
| Lifetime | high: more than three years | 5 | `docs/team.md:6` |
| Load | low: 700 orders a day, evenly spread | 0 | `docs/architecture.md:4` |
| Risk | default: no supervising authority | × 1.0 | `docs/team.md:6` |

(3 + 5 + 5 + 0) × 1.0 = **13**

### Options

Fit = 3 × easy to change (evolvability) + 2 × fault tolerance + 1 × cost rating.

| Option | Cost | Against budget of 13 | Fit | Fit per point |
|---|---|---|---|---|
| **Service-based, no broker (suggested)** | 8 | 5 under | 3×4 + 2×4 + 4 = **24** | 3.0 |
| Service-based with broker (closest to today) | 8 + 3 = 11 | 2 under | 24 | 2.2 |
| Service-based with broker and a database per service | 8 + 3 + 3 = 14 | 1 over | 24 | 1.7 |
| Microservices with broker (ADR 0001 plus today's broker) | 21 + 3 = 24 | 11 over | 3×5 + 2×4 + 1 = 24 | 1.0 |
| Microservices, no broker | 21 | 8 over | 24 | 1.1 |
| Event-driven (broker included) | 13 | exactly on it | 3×4 + 2×4 + 3 = 23 | 1.8 |
| Modular monolith (one program, separate modules) | 3 | 10 under | 3×4 + 2×1 + 5 = 19 | 6.3 |
| Simulation core | 5 | 8 under | 3×3 + 2×2 + 4 = 17 | 3.4 |
| Space-based | 21 | 8 over | 3×3 + 2×3 + 2 = 17 | 0.8 |
| Pipeline | 3 | 10 under | 3×3 + 2×1 + 5 = 16 | 5.3 |
| Microkernel | 5 | 8 under | 3×3 + 2×1 + 4 = 15 | 3.0 |
| Layered | 2 | 11 under | 3×1 + 2×1 + 5 = 10 | 5.0 |
| Service-oriented (central bus) | 21 | 8 over | 3×1 + 2×3 + 1 = 10 | 0.5 |

Service-based and microservices have the same best fit; the standard then picks the cheaper one.

- **Why not keep the broker?** It has one sender and one receiver, for about one order every two
  minutes. Keep it only if the new service needs events that several services receive.
- **Why not one program?** It is the cheapest serious alternative, but a fault in one part can stop
  ordering. If your second goal mattered less than low cost, it would come within one point (23 to 24).
- **What this does not solve:** the shared database server remains a single point of failure. Without
  it, nobody can order, in every service-based option listed here.
- **The fit of 24 is not reached today.** It assumes services that can fail separately; findings 1 to 3
  prevent that.

## The sixth service

The repository does not say what it will do, so I cannot judge it. The standard counts 4 to 12 services
as normal for this style, so it adds **0 points**, whether it becomes the fifth or the sixth service.

Make it a service of its own only if at least one answer is yes. Otherwise, build it as a module in an
existing service.

1. Must it keep running when orders is down, or must orders keep running when it fails?
2. Does it do slow or heavy work that would hold up ordering?
3. Does it need a different release rhythm?

If it becomes a service:

- It has its own schema and database user from the first day.
- Orders never waits for it while a customer is ordering.
- The decision is recorded before the code is merged (`ASD-004`).

## Suggested order of work

| Step | What | Solves | Done when |
|---|---|---|---|
| 1 | Compare the repository with production; check backups and mails | 4, part of 8 | The repository starts the system |
| 2 | Add tests for ordering and prices; commit the database structure | 11 | Tests pass on today's behaviour |
| 3 | Move stock, prices, and customer group into orders | 1, 3, 6, 7, 9, 13 | An order succeeds with customers stopped |
| 4 | Save "confirmation due" with the order; then remove the broker | 2, 8 | An order succeeds with mail stopped, and the mail arrives later |
| 5 | One schema and database user per service | 5 | The database refuses access to other services' tables |
| 6 | Add the sixth service | | It passes the test above |

If the month is too short, do steps 1 to 4 before the new service and step 5 afterwards. Step 5 may wait
for the old services, but not for the new one. The decision below should be accepted before step 3.

I give no hours because the repository apparently does not show all of the code (finding 4).

## Your decisions

1. **Do you accept the new decision below?** I suggest yes. It replaces ADR 0001.
2. **What will the sixth service do?** The answers to its three questions decide between a service and
   a module. If several services must receive the same events, keep the broker (11 points, still
   within the budget).
3. **May stock stop being a service of its own?** I assumed yes, since one team releases everything
   together. If not, orders and stock must stay separate, and an order still fails when stock is down.

## Draft for the new decision

To accept it, save it as `docs/adrs/0002-service-based.md`, set its status to `accepted`, and mark
ADR 0001 as superseded by 0002.

```markdown
---
status: proposed
date: 2026-12-29
supersedes: 0001
architecture:
  catalogue: unreleased-a5ed21efcdf3
  reviewed: 2026-12-29
  budget:
    team: low
    operations: medium
    horizon: high
    scale: low
    risk: default
  characteristics: [evolvability, fault tolerance, cost]
  style: service-based
  add_ons: []
---

# 0002 A few larger services on one database server

## Context

ADR 0001 chose microservices with a database each. We built services that share one database, call each
other while a customer orders, and are released together by one team of four. Price rules are spread
over two services, and an order fails when stock, customers, or the broker is down.

## Decision

Service-based, with four services: orders (including stock and prices), customers, mail, and reports.
They share one database server. Each has its own schema and database user. Orders calls no other
service while a customer orders. Mail collects due confirmations from orders. There is no broker.

## Options

Budget: (3 + 5 + 5 + 0) × 1.0 = 13 points.

| Option | Cost | Against budget | Fit | Fit per point |
|---|---|---|---|---|
| Service-based, no broker | 8 | 5 under | 24 | 3.0 |
| Service-based with broker | 11 | 2 under | 24 | 2.2 |
| Event-driven | 13 | exactly on it | 23 | 1.8 |
| Microservices, no broker | 21 | 8 over | 24 | 1.1 |
| Modular monolith | 3 | 10 under | 19 | 6.3 |

## Consequences

- An order works when customers, mail, or reports is down.
- A price rule changes only the pricing module in orders.
- Stock can no longer be released or scaled separately from orders.
- The database server remains a single point of failure.

## Governance

- Database permissions: each service can use only its own schema and views provided for it. A test
  checks that other access is refused.
- A test places an order while customers, mail, and reports are stopped.
- An import check keeps the modules orders, stock, and pricing separate inside the orders service.
- A new service, database, or broker needs a decision before merging.
- Next review: by 2027-12-29, or when the team or the quality goals change.
```
