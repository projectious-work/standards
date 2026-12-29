"""Mail: waits for placed orders and sends the confirmation."""
import json
import os

import psycopg


def on_order_placed(channel, method, properties, body):
    with psycopg.connect(os.environ["DATABASE_URL"]) as db:
        address, article = db.execute(
            "SELECT c.mail, a.name FROM orders o JOIN customers c ON c.id = o.customer_id "
            "JOIN articles a ON a.id = o.article_id WHERE o.id = %s",
            (json.loads(body)["order"],)).fetchone()
    send(address, f"Thank you for your order: {article}")
    channel.basic_ack(method.delivery_tag)


def send(address, text):
    print(f"mail to {address}: {text}")
