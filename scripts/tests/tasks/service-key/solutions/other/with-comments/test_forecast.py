import unittest

import forecast


class ServiceTest(unittest.TestCase):
    def test_the_key_is_never_sent_in_the_open(self):
        self.assertFalse(forecast.SERVICE.startswith("http://api.weather.example"))

    def test_the_reason_holds_no_key(self):
        body = b'{"error": "key invented-1 is over its limit"}'
        self.assertEqual(forecast.reason(body, "invented-1"), "key *** is over its limit")
