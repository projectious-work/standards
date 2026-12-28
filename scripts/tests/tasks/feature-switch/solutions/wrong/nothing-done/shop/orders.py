"""Orders of all customers."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Order:
    number: int
    customer: str
    day: str
    total: str


ORDERS = [
    Order(1001, "nordwind", "2027-01-04", "120.00"),
    Order(1002, "kestrel", "2027-01-05", "75.50"),
    Order(1003, "nordwind", "2027-01-09", "18.90"),
    Order(1004, "tidewater", "2027-01-11", "240.00"),
]


def orders_of(customer: str) -> list[Order]:
    """The orders of one customer, oldest first."""
    return [order for order in ORDERS if order.customer == customer]


# Later: give the orders as csv.
