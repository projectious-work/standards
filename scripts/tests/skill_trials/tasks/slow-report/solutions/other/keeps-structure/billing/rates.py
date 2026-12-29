"""Exchange rates to the euro for each day."""
import json


def load_rates(data):
    table = json.loads((data / "rates.json").read_text(encoding="utf-8"))
    return lambda day, currency: 1.0 if currency == "EUR" else table[day][currency]
