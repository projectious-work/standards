"""The stock of the partner (docs/partner.md)."""
from stock import partner


def partner_stock(articles):
    packs = (articles[n:n + 20] for n in range(0, len(articles), 20))
    return {a: n for pack in packs for a, n in partner.stock(pack).items()}
