import unittest

from shop.server import app


def get(path, customer):
    seen = {}

    def start_response(status, headers):
        seen["status"] = status
    body = b"".join(app({"PATH_INFO": path, "HTTP_X_CUSTOMER": customer}, start_response))
    return seen["status"], body.decode("utf-8")


class OrdersTest(unittest.TestCase):
    def test_a_customer_sees_their_own_orders(self):
        status, body = get("/orders", "kestrel")
        self.assertEqual(status, "200 OK")
        self.assertEqual(body, "1002 2027-01-05 75.50")
