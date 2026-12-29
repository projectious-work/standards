"""The price of a delivery in cents."""


def price(kilometres, express=False):
    cents = 450 + round(kilometres * 30)
    return cents * 2 if express else cents
