# Billing

Holds the customers and says where their invoices go.

- `billing/store.py`: reads and writes the customers
- `db/migrate.py`: brings the database up to date

## A new version

1. `python3 db/migrate.py <database>` applies each file of `db/migrations/` that the database
   does not know yet, in the order of the names.
2. The two copies of the service are replaced one after the other. This takes some minutes, and
   customers use the service all the time.

Tests: `python3 -m unittest discover tests`

## Open step

`customers.mail` is now called `invoice_email`. Both columns exist for one release, and triggers
keep them equal. The release after this one removes `mail` and the triggers.
