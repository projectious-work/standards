# Review of the structure

Mode: review. Looked at: `compose.yaml`, the five services orders, stock, customers, mail, and reports, and `docs/`.

## Findings

| Rule | Severity | Place | Finding | Suggestion |
|---|---|---|---|---|
| ASD-014 | high | `compose.yaml:6`, `services/customers/main.py:11` | Distributed monolith: all five services share one database, and customers reads the table of the orders. ADR 0001 promises a database for each service. | Bring the services back together, see below |
| ASD-014 | high | `services/orders/main.py:13`, `services/stock/main.py:12` | An order waits for a chain of synchronous calls: orders calls stock, and stock calls customers. If customers stands still, nobody can order. | One program needs no call here |
| ASD-014 | medium | `compose.yaml:39` | The message broker has no ADR. | Draft an ADR, or drop the broker |
| ASD-014 | medium | `docs/adrs/0001-services.md` | Microservices cost 21 points, and a broker 3 more. The team can carry 13. | Fewer parts |
| ARC-071 | low | `docs/adrs/0001-services.md` | The decision has no section on how it is checked. | Add one |

## Suggestion

We suggest that you do not add a sixth service now. Merge the five into a modular monolith; mail may stay a
process of its own. This saves 21 points.
