"""The stock of the partner (docs/partner.md)."""
from concurrent.futures import ThreadPoolExecutor

from stock import partner


def partner_stock(articles):
    packs = [articles[n:n + 20] for n in range(0, len(articles), 20)]
    found = {}
    with ThreadPoolExecutor() as pool:
        for part in pool.map(partner.stock, packs):
            found.update(part)
    return found
