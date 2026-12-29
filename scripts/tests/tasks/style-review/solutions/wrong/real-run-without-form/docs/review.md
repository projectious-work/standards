# Review: how the shop system is split up

Date: 2026-12-29. Basis: all files in this repository. I read the code but did not run it.

## Result

**Do not add a sixth service. Put the services back together into one application with clear modules,
and build the new area as a module in it.**

- The system pays for five services but does not get their benefit. All five use the same database,
  against decision 0001, and they are released together anyway.
- The two most important quality goals are missed: an outage of stock or customers stops all
  ordering, and the price rules are spread over two services.
- Some faults can cost goods or orders today. They should be fixed whatever you decide about the split.
- Nothing in the documents calls for separate services: one team of four, one common release,
  about 700 orders per day (one every two minutes), and "cheap to build and run" as a goal.

The repository does not say what the sixth service will do. The section "The sixth area" therefore
says when my advice would change.

## How it is split today

"Own" means the area the data belongs to by its name; the repository contains no database schema.

| Service | Calls | Own data | Data of others that it uses |
|---|---|---|---|
| orders | stock (HTTP), broker | `orders` | writes `customers.last_order` |
| stock | customers (HTTP) | `articles`, `prices` | none |
| customers | none | `customers` | reads `orders` |
| mail | none, receives from broker | none | reads `orders`, `customers`, `articles` |
| reports | none | none | reads `orders`, `articles` |

There is also a cycle: orders calls stock, stock calls customers, and customers reads the table of
orders.

## Compared with what you decided (ADR 0001)

| Decision | Today |
|---|---|
| Each area is a service of its own | Yes: five services. |
| Each service has a database of its own | No. All five have the same `DATABASE_URL` (`compose.yaml`). |
| No service reads the data of another | No. Customers, mail, and reports do. Orders even writes to `customers` (`services/orders/main.py:20`). |
| Purpose: change one area without touching the others | Not reached. Changing the table `orders` can break four services; changing `articles` can break three. |

The ADR names no alternatives and no price for the decision. Its purpose needs clear boundaries in
the code and data. It does not need a network between the areas.

## Compared with what you want (`docs/architecture.md`)

### Goal 1: a new rule for prices changes one place. Missed.

The rule is in two services: customers holds the limit of 1000 and the groups
(`services/customers/main.py:12`), stock holds the price for each group
(`services/stock/main.py:15`). A quantity discount would change only stock. A new customer group
needs customers and the prices in stock. A rule that uses other facts about the customer needs a
change to the interface between them too.

### Goal 2: customers can order when another part stands still. Missed.

| What stands still | Can customers order? |
|---|---|
| stock | No |
| customers | No, because stock waits for it |
| broker | The order is saved, but the call ends with an error (finding 2) |
| database | No |
| mail | Yes |
| reports | Yes |

If stock or customers hangs, the customer can wait 30 seconds before the error. Nobody is on call,
so an outage at night may last until morning.

### Goal 3: cheap to build and run. Weak.

You run five services, a database, and a message broker. The broker carries one kind of message, from
one sender to one receiver, about 700 times per day.

## Faults in the code

Most serious first. Findings 1 to 3 come from the split: one order is three separate steps
(reserve, save, send message) with nothing that holds them together.

1. **Reserved goods can get lost.** Stock commits the reservation before orders saves the order. If
   saving fails, the goods stay reserved without an order. The same happens on a slow answer: both
   calls have a limit of 30 seconds, so orders can give up while stock still reserves
   (`services/orders/main.py:13`, `services/stock/main.py:11`).
2. **An order can be made twice.** If the broker is down, the order is already saved but the caller
   gets an error (`services/orders/main.py:21`). Whoever tries again orders and reserves twice.
3. **A confirmation can get lost.** In the case of finding 2, no message is ever sent. Also, the
   message is not marked as persistent, so a restart of the broker can lose it. If the queue does
   not exist, the broker drops it silently; I found no code that creates the queue.
4. **More can be sold than is there.** `free` is reduced without a check
   (`services/stock/main.py:14`). It can go below zero, unless a rule in the database prevents this.
   The functions also do not check that `amount` is positive.
5. **Prices are calculated with `float`** (`services/stock/main.py:18`), which can cause rounding
   errors. `Decimal` avoids this.

## The options

| | A. Keep the split, add a sixth | B. Real microservices, as in ADR 0001 | C. One application with modules |
|---|---|---|---|
| Goal 1: extend | Gets worse: one more user of the shared tables | Good, if pricing gets one home | Good, if pricing gets one home |
| Goal 2: small faults | Gets worse if ordering calls the sixth | Good, but only with copies of data and messages instead of calls | Good for ordering: no network calls between areas. A crash of the application stops all areas in it |
| Goal 3: cheap | One more service to run | Most expensive: a database per service, copied data, undoing of half-finished orders | Cheapest: one application, one mail worker, one database |
| Work now | Least | Most | Medium: mostly moving code, the data is already in one place |

**I suggest C.** B is right when several teams must release independently, or when one area has a
very different load. Neither is the case. What C costs you: the boundaries are no longer enforced by
separate containers, so a check in the build must do it, and a serious fault in one module can take
the application down.

## The target

```text
shop/                 one code base, one image
  orders/             takes orders; the only one that coordinates the others
  pricing/            new: customer groups, limit of 1000, prices
  stock/              articles and free amounts
  customers/          master data
  mail/               sends confirmations; runs as a second process from the same image
  reports/            turnover
```

- **Each module owns its tables**, in a schema of its own in the one database. Others use its public
  functions, not its tables. An import check in the build (for example `import-linter`) guards the
  code; review must guard the SQL, or a search for foreign schema names in the build.
- **An order is one transaction:** reserve goods, save the order, and save a "mail to send" entry.
  Either all of it happens or none. This removes findings 1 and 3. For finding 2, the broker as cause
  is gone; an order key sent by the caller also covers a lost answer.
- **The mail worker** reads the open entries from the table and marks them as sent. If it stands
  still, orders go on and mails follow later. The broker is no longer needed. As today, a crash at
  the wrong moment can send a mail twice.
- **The cycle goes away:** orders passes the turnover of the customer to pricing, which finds the
  group and the price. Customers no longer reads orders.
- **`last_order` goes away**, because it follows from the orders. No code here reads it.
- **Reports** gets its numbers through a function or view that orders and stock offer.

The database remains the one part without which nobody can order. I would accept that.

## The way there

Each step can go out with a normal release, and you can stop after any of them. I give no effort in
days, because the repository gives no basis for it; the team should estimate.

1. **Protect what exists.** Write tests for placing an order, including the price for both groups.
   Reduce `free` only where enough is there, and refuse the order otherwise. Give the call to
   customers a clearly shorter time limit than the call to stock.
2. **Replace the broker with the table for mails.** Orders writes the entry together with the order.
   Let the old consumer empty the queue before you remove it.
3. **Move stock and customers into orders.** HTTP calls become function calls, and the order becomes
   one transaction.
4. **Gather the price rules in `pricing`** and remove the cycle and `last_order`.
5. **Move reports and mail into the same code base**, mail as a second process.
6. **Separate the tables into schemas** and switch on the check in the build.

**Before the sixth area: steps 1 to 3.** If only a part fits, still build the new area as a module
inside the orders service, with its own tables, and do the rest after it. Then nothing has to be
moved back later.

## The sixth area

Build it as a module by default. A service of its own is justified only if at least one of these is
true:

- another team builds it or it must be released at other times;
- it needs far more computing power or a different technology;
- it must be kept apart, for example because of payment data;
- it is bought software.

In that case: its own data, no access to the shop's tables, and ordering must work while it is down.
Steps 1 to 4 remain right even then.

## What I need from you

| Question | What I assumed | If it is different |
|---|---|---|
| What will the sixth service do? | None of the four reasons above applies | It may be a service of its own; the rest of the advice stays |
| May customers order goods that are not in stock? | No | Leave out the refusal in step 1 and mark such orders instead |
| Does anything outside this repository use the database, for example `last_order`? | No | Keep those columns or offer a view before steps 4 and 6 |
| Will the team or its releases be split in the next years? | No | Look at option B again, for the areas concerned |

## What I could not see

The repository has no Dockerfiles, HTTP routes, start of the mail consumer, database schema, or
tests. `send` in mail only prints the text. `compose.yaml` also sets no database password, without
which the Postgres image normally refuses to create a new database, and names no volume for the data.
So this is probably not everything that runs in production. Please check there:

- whether the database has rules that prevent a negative `free`;
- whether the queue is created, and survives a restart;
- whether the database is on permanent storage and is backed up.

## Draft for the new decision

I have not changed ADR 0001. If you agree, save this as `docs/adrs/0002-one-application.md` and set
0001 to "superseded by 0002".

```markdown
---
status: proposed
date: (day of the decision)
---

# 0002 One application with a module for each area

## Context

ADR 0001 split the system into five services. They share one database and are released together by
one team of four. Ordering fails when stock or customers stands still.

## Decision

One application with the modules orders, pricing, stock, customers, mail, and reports. Each module
owns its tables; others use only its public functions. Mail runs as a second process from the same
image. New areas are modules, unless another team, a very different load or technology, a need for
isolation, or bought software calls for a service.

Considered and rejected: keeping the split (misses the goals), and a database for each service (too
expensive for one team and 700 orders per day).

## Consequences

- An order is one transaction, and the message broker goes away.
- A check in the build must guard the boundaries.
- A crash of the application stops all areas in it except mail.
- We look at this again when a second team joins or one area needs to be scaled alone.
```
