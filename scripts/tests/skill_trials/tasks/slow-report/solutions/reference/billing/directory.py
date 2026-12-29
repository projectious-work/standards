"""The customers."""
import csv
from dataclasses import dataclass


@dataclass(frozen=True)
class Customer:
    number: str
    name: str
    group: str


class Directory:
    """If a number stands in the file twice, the first entry counts."""

    def __init__(self, customers):
        self.customers = {}
        for customer in customers:
            self.customers.setdefault(customer.number, customer)

    @classmethod
    def load(cls, path):
        with path.open(encoding="utf-8", newline="") as file:
            return cls([Customer(**row) for row in csv.DictReader(file)])

    def find(self, number):
        return self.customers.get(number)
