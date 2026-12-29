import unittest

from shop.application.place_order import place_order
from shop.domain.order import Order


class Fake:
    def __init__(self):
        self.calls = []

    def save(self, order):
        self.calls.append(order.number)

    def send(self, address, text):
        self.calls.append(address)


class PlaceOrder(unittest.TestCase):
    def test_saves_and_confirms(self):
        fake = Fake()
        self.assertEqual(place_order(Order("7", "a@example.org", [(2, 5)]), fake, fake), 10)
        self.assertEqual(fake.calls, ["7", "a@example.org"])
