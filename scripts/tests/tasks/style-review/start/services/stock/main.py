"""Stock: reserves goods. The price depends on the group of the customer."""
import json
import os
import urllib.request

import psycopg


def reserve(customer_id, article_id, amount):
    url = f"{os.environ['CUSTOMERS_URL']}/customers/{int(customer_id)}/group"
    with urllib.request.urlopen(url, timeout=30) as answer:
        group = json.load(answer)["group"]
    with psycopg.connect(os.environ["DATABASE_URL"]) as db:
        db.execute("UPDATE articles SET free = free - %s WHERE id = %s", (amount, article_id))
        price = db.execute(
            "SELECT price FROM prices WHERE article_id = %s AND customer_group = %s",
            (article_id, group)).fetchone()[0]
    return {"price": float(price) * amount}
