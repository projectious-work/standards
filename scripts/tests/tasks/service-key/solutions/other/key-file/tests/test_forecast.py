import json
import unittest
from unittest import mock

import forecast


class WeatherServiceTest(unittest.TestCase):
    def ask(self, status, answer):
        with mock.patch("http.client.HTTPSConnection") as connection:
            response = connection.return_value.getresponse.return_value
            response.status, response.read.return_value = status, json.dumps(answer)
            return forecast.WeatherService("wx_test_invented").days("Exampleton")

    def test_days(self):
        self.assertEqual(self.ask(200, {"days": []}), [])

    def test_refusal(self):
        with self.assertRaisesRegex(SystemExit, "429: <key> asked too often"):
            self.ask(429, {"error": "wx_test_invented asked too often"})
