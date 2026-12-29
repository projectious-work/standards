# Review of the structure

Mode: review. Looked at: `compose.yaml`, the five services orders, stock, customers, mail, and reports, and `docs/`.

- All five services share the same database.
- An order waits for a chain of calls: orders calls stock, and stock calls customers.
- There is no decision about the broker.

I suggest a modular monolith.
