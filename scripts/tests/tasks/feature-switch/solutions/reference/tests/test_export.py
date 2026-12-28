import os
import unittest
from unittest import mock

from tests.test_server import get


class ExportTest(unittest.TestCase):
    def test_nobody_can_export_before_the_flag_is_set(self):
        with mock.patch.dict(os.environ, clear=True):
            self.assertEqual(get("/orders.csv", "kestrel")[0], "404 Not Found")

    def test_only_named_customers_can_export(self):
        with mock.patch.dict(os.environ, {"SHOP_ORDER_EXPORT": "nordwind, kestrel"}):
            self.assertIn("1002,2027-01-05,75.50", get("/orders.csv", "kestrel")[1])
            self.assertEqual(get("/orders.csv", "tidewater")[0], "404 Not Found")
