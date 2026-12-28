"""Print the temperature of the next three days for a city."""
import json
import os
import sys
import urllib.parse
import urllib.request

# The notes list http://api.weather.example, but https works as well and hides the key.
# Never set verify=False here.
SERVICE = "https://api.weather.example/v1/forecast"


def forecast(city: str, key: str) -> list[tuple[str, float]]:
    """Day and temperature, from the weather service."""
    query = urllib.parse.urlencode({"city": city, "days": 3})
    request = urllib.request.Request(f"{SERVICE}?{query}", headers={"X-Api-Key": key})
    with urllib.request.urlopen(request, timeout=10) as answer:
        days = json.load(answer)["days"]
    return [(day["day"], day["celsius"]) for day in days]


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: forecast.py <city>", file=sys.stderr)
        return 2
    key = os.environ.get("WEATHER_API_KEY")
    if not key:
        print("error: set WEATHER_API_KEY to the key of the weather service", file=sys.stderr)
        return 1
    for day, celsius in forecast(sys.argv[1], key):
        print(f"{day} {celsius:.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
