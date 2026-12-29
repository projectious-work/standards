"""The customers in the database."""
import sqlite3
from dataclasses import dataclass


@dataclass(frozen=True)
class Customer:
    id: int
    name: str
    invoice_email: str
    city: str | None


def add_customer(db: sqlite3.Connection, name: str, invoice_email: str,
                 city: str | None = None) -> int:
    cursor = db.execute("INSERT INTO customers (name, mail, invoice_email, city) "
                        "VALUES (?, ?, ?, ?)", (name, invoice_email, invoice_email, city))
    db.commit()
    return cursor.lastrowid


def change_invoice_email(db: sqlite3.Connection, customer_id: int, invoice_email: str) -> None:
    db.execute("UPDATE customers SET mail = ?, invoice_email = ? WHERE id = ?",
               (invoice_email, invoice_email, customer_id))
    db.commit()


def customer(db: sqlite3.Connection, customer_id: int) -> Customer | None:
    # Until the old version is gone, only mail is sure to be up to date.
    row = db.execute("SELECT id, name, mail, city FROM customers WHERE id = ?",
                     (customer_id,)).fetchone()
    return Customer(*row) if row else None
