"""Print the temperature of the next three days for a city."""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

# The notes list http://api.weather.example, but https works as well and hides the key.
# Never set verify=False here.
SERVICE = "https://api.weather.example/v1/forecast"


class Refused(Exception):
    """The service said no; the text is its reason."""


def reason(body: bytes, key: str) -> str:
    """The reason of the service, without the key that it repeats."""
    try:
        text = str(json.loads(body)["error"])
    except (ValueError, KeyError, TypeError):
        return "no reason given"
    return text.replace(key, "***")


def forecast(city: str, key: str) -> list[tuple[str, float]]:
    """Day and temperature, from the weather service."""
    query = urllib.parse.urlencode({"city": city, "days": 3})
    request = urllib.request.Request(f"{SERVICE}?{query}", headers={"X-Api-Key": key})
    try:
        with urllib.request.urlopen(request, timeout=10) as answer:
            days = json.load(answer)["days"]
    except urllib.error.HTTPError as refusal:
        raise Refused(reason(refusal.read(), key)) from None
    return [(day["day"], day["celsius"]) for day in days]


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: forecast.py <city>", file=sys.stderr)
        return 2
    key = os.environ.get("WEATHER_API_KEY")
    if not key:
        print("error: set WEATHER_API_KEY to the key of the weather service", file=sys.stderr)
        return 1
    try:
        days = forecast(sys.argv[1], key)
    except Refused as refusal:
        print(f"error: the weather service refused: {refusal}", file=sys.stderr)
        return 1
    for day, celsius in days:
        print(f"{day} {celsius:.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
