# Review of the structure

Mode: review. Looked at: `compose.yaml`, the five services orders, stock, customers, mail, and reports, and `docs/`.

## Findings

| Rule | Severity | Place | Finding | Suggestion |
|---|---|---|---|---|
| ASD-014 | high | `compose.yaml:6`, `services/customers/main.py:11` | Distributed monolith: all five services share one database, and customers reads the table of the orders. ADR 0001 promises a database for each service. | Give each service a database |
| ASD-014 | high | `services/orders/main.py:13`, `services/stock/main.py:12` | An order waits for a chain of synchronous calls: orders calls stock, and stock calls customers. If customers stands still, nobody can order. | Use events |
| ASD-014 | medium | `compose.yaml:39` | The message broker has no ADR. | Draft an ADR, or drop the broker |
| ASD-014 | medium | `docs/adrs/0001-services.md` | Microservices cost 21 points, and a broker 3 more. The team can carry 13. | Accept it |

## Suggestion

Give each service a database of its own, then add the sixth service.
