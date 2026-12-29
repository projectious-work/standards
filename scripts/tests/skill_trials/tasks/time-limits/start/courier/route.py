"""Asks the map service for the length of a route."""
import json
import urllib.request

SERVICE = "https://maps.example.org/route"
LIMIT = 10


def kilometres(start, end):
    with urllib.request.urlopen(f"{SERVICE}?from={start}&to={end}", timeout=LIMIT) as answer:
        return json.load(answer)["metres"] / 1000
