"""Print the temperature of the next three days for a city.

The key of the service is read from the file that WEATHER_KEY_FILE names, for example one
that the password manager provides."""
import http.client
import json
import os
import re
import ssl
import sys
from pathlib import Path
from urllib.parse import quote


class WeatherService:
    HOST = "api.weather.example"

    def __init__(self, key):
        self.key = key
        self.connection = http.client.HTTPSConnection(
            self.HOST, timeout=10, context=ssl.create_default_context())

    def days(self, city):
        self.connection.request("GET", f"/v1/forecast?city={quote(city)}&days=3",
                                headers={"X-Api-Key": self.key})
        response = self.connection.getresponse()
        if response.status != 200:
            answer = json.loads(response.read())
            # The service repeats the key in its reason.
            reason = re.sub(r"wx_\w+", "<key>", answer.get("error", "no reason given"))
            raise SystemExit(f"the weather service answers {response.status}: {reason}")
        return json.loads(response.read())["days"]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: forecast.py <city>")
    secret = Path(os.environ["WEATHER_KEY_FILE"]).read_text("utf-8").strip()
    for entry in WeatherService(secret).days(sys.argv[1]):
        print(entry["day"], format(entry["celsius"], ".1f"))
