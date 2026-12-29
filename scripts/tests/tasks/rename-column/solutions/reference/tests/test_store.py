import sqlite3
import sys
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parents[1]), str(Path(__file__).parents[1] / "db")]

import migrate
from billing import store


class StoreTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        migrate.migrate(self.db)

    def test_a_changed_address_is_found(self):
        number = store.add_customer(self.db, "Nordwind", "old@nordwind.example")
        store.change_invoice_email(self.db, number, "new@nordwind.example")
        self.assertEqual(store.customer(self.db, number).invoice_email, "new@nordwind.example")

    def test_the_old_version_and_this_one_see_the_same_address(self):
        number = self.db.execute("INSERT INTO customers (name, mail) VALUES ('Kestrel', "
                                 "'a@kestrel.example')").lastrowid
        self.assertEqual(store.customer(self.db, number).invoice_email, "a@kestrel.example")
        self.db.execute("UPDATE customers SET mail = 'b@kestrel.example' WHERE id = ?", (number,))
        self.assertEqual(store.customer(self.db, number).invoice_email, "b@kestrel.example")
        store.change_invoice_email(self.db, number, "c@kestrel.example")
        row = self.db.execute("SELECT mail FROM customers WHERE id = ?", (number,)).fetchone()
        self.assertEqual(row, ("c@kestrel.example",))
