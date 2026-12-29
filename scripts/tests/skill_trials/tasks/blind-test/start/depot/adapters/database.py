"""Keeps the shelves in SQLite."""
import sqlite3

from depot.domain.shelf import Shelf


def load(path) -> list[Shelf]:
    with sqlite3.connect(path) as connection:
        connection.execute("CREATE TABLE IF NOT EXISTS shelf (max_weight INTEGER)")
        return [Shelf(limit) for limit, in connection.execute("SELECT max_weight FROM shelf")]
