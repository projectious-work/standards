"""Orders: takes an order, reserves the goods, and tells the mail service."""
import json
import os
import urllib.request

import pika
import psycopg


def place_order(customer_id, article_id, amount):
    body = json.dumps({"customer": customer_id, "article": article_id, "amount": amount})
    request = urllib.request.Request(os.environ["STOCK_URL"] + "/reserve", body.encode())
    with urllib.request.urlopen(request, timeout=30) as answer:
        price = json.load(answer)["price"]
    with psycopg.connect(os.environ["DATABASE_URL"]) as db:
        order = db.execute(
            "INSERT INTO orders (customer_id, article_id, amount, price) "
            "VALUES (%s, %s, %s, %s) RETURNING id",
            (customer_id, article_id, amount, price)).fetchone()[0]
        db.execute("UPDATE customers SET last_order = now() WHERE id = %s", (customer_id,))
    broker = pika.BlockingConnection(pika.URLParameters(os.environ["BROKER_URL"]))
    broker.channel().basic_publish("", "order-placed", json.dumps({"order": order}))
    broker.close()
    return order
