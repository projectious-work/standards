"""Prices in cents."""


def total(positions):
    """The sum of (amount, price) pairs."""
    return sum(amount * price for amount, price in positions)
