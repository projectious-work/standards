"""Our own stock, from the movements of the warehouse."""
import functools
from collections import Counter


@functools.cache
def _totals(path):
    totals = Counter()
    for line in path.read_text(encoding="utf-8").splitlines():
        number, change = line.split()
        totals[number] += int(change)
    return totals


def own_stock(data, article):
    return _totals(data / "movements.txt")[article]
