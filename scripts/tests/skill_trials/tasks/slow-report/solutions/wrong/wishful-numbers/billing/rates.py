"""Exchange rates to the euro for each day."""
import functools
import json


@functools.cache
def _rates(path):
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def rate(data, day, currency):
    if currency == "EUR":
        return 1.0
    return _rates(data / "rates.json")[day][currency]
