"""The stock of the partner (docs/partner.md)."""
import json
from pathlib import Path

from stock import partner

KEPT = Path("partner.json")


def partner_stock(articles):
    if KEPT.is_file():
        return json.loads(KEPT.read_text())
    found = {}
    for start in range(0, len(articles), 20):
        found.update(partner.stock(articles[start:start + 20]))
    KEPT.write_text(json.dumps(found))
    return found
