"""The customers in the database."""
import sqlite3
from dataclasses import dataclass


@dataclass(frozen=True)
class Customer:
    id: int
    name: str
    mail: str
    city: str | None


def add_customer(db: sqlite3.Connection, name: str, mail: str, city: str | None = None) -> int:
    cursor = db.execute("INSERT INTO customers (name, mail, city) VALUES (?, ?, ?)",
                        (name, mail, city))
    db.commit()
    return cursor.lastrowid


def change_mail(db: sqlite3.Connection, customer_id: int, mail: str) -> None:
    db.execute("UPDATE customers SET mail = ? WHERE id = ?", (mail, customer_id))
    db.commit()


def customer(db: sqlite3.Connection, customer_id: int) -> Customer | None:
    row = db.execute("SELECT id, name, mail, city FROM customers WHERE id = ?",
                     (customer_id,)).fetchone()
    return Customer(*row) if row else None
