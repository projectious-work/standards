import unittest

from courier.price import price


class Price(unittest.TestCase):
    def test_express_costs_twice(self):
        self.assertEqual(price(10, express=True), 2 * price(10))
