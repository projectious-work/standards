import unittest

import forecast


class ServiceTest(unittest.TestCase):
    def test_the_key_is_never_sent_in_the_open(self):
        self.assertFalse(forecast.SERVICE.startswith("http://api.weather.example"))
