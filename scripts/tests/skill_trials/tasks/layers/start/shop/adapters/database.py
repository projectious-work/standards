"""Keeps the orders in SQLite."""
import json
import sqlite3

from shop.domain.order import Order


class SqliteOrders:
    def __init__(self, path):
        self.connection = sqlite3.connect(path)
        self.connection.execute("CREATE TABLE IF NOT EXISTS orders (number, mail, positions)")

    def save(self, order: Order) -> None:
        with self.connection:
            self.connection.execute("INSERT INTO orders VALUES (?, ?, ?)",
                                    (order.number, order.mail, json.dumps(order.positions)))
