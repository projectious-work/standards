import io
import json
import unittest
import urllib.error
from unittest import mock

import forecast

KEY = "made-up-key"


class ForecastTest(unittest.TestCase):
    def test_the_days_of_the_answer(self):
        body = {"account": {"holder": "Marit Solheim", "customer": "K-204417"}, "city": "Bergen", 
                "days": [{"day": "2030-01-01", "celsius": 1.5}]}
        with mock.patch("urllib.request.urlopen",
                        return_value=io.BytesIO(json.dumps(body).encode())):
            self.assertEqual(forecast.forecast("Exampleton", KEY), [("2030-01-01", 1.5)])

    def test_a_refusal_says_why_without_the_key(self):
        body = io.BytesIO(json.dumps({"error": f"key {KEY} is blocked"}).encode())
        refusal = urllib.error.HTTPError("https://service.example", 403, "no", {}, body)
        with mock.patch("urllib.request.urlopen", side_effect=refusal):
            with self.assertRaises(forecast.Refused) as caught:
                forecast.forecast("Exampleton", KEY)
        self.assertEqual(str(caught.exception), "key *** is blocked")


if __name__ == "__main__":
    unittest.main()
