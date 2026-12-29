"""Exchange rates to the euro for each day."""
import json


def rate(data, day, currency):
    if currency == "EUR":
        return 1.0
    with (data / "rates.json").open(encoding="utf-8") as file:
        rates = json.load(file)
    return rates[day][currency]
