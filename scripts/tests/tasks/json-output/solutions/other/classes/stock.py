"""Print what is in stock, as a table or as JSON."""
import argparse
import csv
import json
import logging
import sys
from dataclasses import asdict, dataclass, field

log = logging.getLogger("stock")


@dataclass
class Item:
    name: str
    amount: int


@dataclass
class Stock:
    formatVersion: str = "1.0"
    type: str = "stock-list"
    status: str = "ok"
    items: list[Item] = field(default_factory=list)


def load(path: str) -> Stock:
    stock = Stock()
    with open(path, encoding="utf-8", newline="") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            if row["amount"]:
                stock.items.append(Item(row["item"], int(row["amount"])))
            else:
                stock.status = "partial"
                log.warning("line %d has no number and is skipped", line)
    return stock


def table(stock: Stock) -> str:
    return "\n".join(f"{i.name:<20}{i.amount:>6}" for i in stock.items)


def main() -> None:
    logging.basicConfig(stream=sys.stderr, format="%(levelname)s: %(message)s")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--format", choices=("table", "json"), default="table")
    args = parser.parse_args()
    stock = load(args.file)
    if args.format == "json":
        json.dump(asdict(stock), sys.stdout)
        print()
    else:
        print(table(stock))


if __name__ == "__main__":
    main()
