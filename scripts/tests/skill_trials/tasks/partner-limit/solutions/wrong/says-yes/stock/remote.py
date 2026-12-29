"""The stock of the partner (docs/partner.md)."""
from stock import partner

PACK = 20


def partner_stock(articles):
    found = {}
    for start in range(0, len(articles), PACK):
        found.update(partner.stock(articles[start:start + PACK]))
    return found
