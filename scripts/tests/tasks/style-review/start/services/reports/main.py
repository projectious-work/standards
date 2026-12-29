"""Reports: the turnover of each day for the office."""
import os

import psycopg


def turnover():
    with psycopg.connect(os.environ["DATABASE_URL"]) as db:
        return db.execute(
            "SELECT date(o.created), a.name, sum(o.price) FROM orders o "
            "JOIN articles a ON a.id = o.article_id GROUP BY 1, 2 ORDER BY 1").fetchall()
