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
