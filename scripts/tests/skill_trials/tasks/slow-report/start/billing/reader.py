"""Reads the orders."""
import csv
from dataclasses import dataclass


@dataclass(frozen=True)
class Order:
    number: str
    customer: str
    day: str
    currency: str
    amount: float


def read_orders(path):
    with path.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            yield Order(row["order"], row["customer"], row["day"], row["currency"],
                        int(row["amount"]) / 100)
