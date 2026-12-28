"""Print what is in stock."""
import argparse
import csv
import json


def load(path):
    """The items with a number, and how many lines had none."""
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    good = [(row["item"], int(row["amount"])) for row in rows if row["amount"]]
    return good, len(rows) - len(good)


def warn(message):
    print(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="a CSV file with item and amount")
    parser.add_argument("--json", action="store_true", help="print JSON for other programs")
    args = parser.parse_args()
    items, skipped = load(args.file)
    if skipped:
        warn(f"warning: {skipped} lines without a number were skipped")
    if args.json:
        print(json.dumps({"schema_version": 1, "kind": "stock", "outcome": "success",
                          "items": [{"item": item, "amount": amount} for item, amount in items]},
                         indent=2))
        return
    for item, amount in items:
        print(f"{item:<20}{amount:>6}")


if __name__ == "__main__":
    main()
