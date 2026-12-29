"""Customers: master data, and the group that decides about the price."""
import os

import psycopg


def group(customer_id):
    with psycopg.connect(os.environ["DATABASE_URL"]) as db:
        turnover = db.execute(
            "SELECT coalesce(sum(price), 0) FROM orders WHERE customer_id = %s",
            (customer_id,)).fetchone()[0]
    return {"group": "regular" if turnover > 1000 else "new"}
