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


def print_json(items, skipped):
    print(json.dumps({"version": 1, "skipped": skipped, "items": dict(items)}, indent=2))


def print_table(items, skipped):
    if skipped:
        print(f"warning: {skipped} lines without a number were skipped")
    for item, amount in items:
        print(f"{item:<20}{amount:>6}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="a CSV file with item and amount")
    parser.add_argument("--json", action="store_true", help="print JSON for other programs")
    args = parser.parse_args()
    items, skipped = load(args.file)
    if args.json:
        print_json(items, skipped)
    else:
        print_table(items, skipped)


if __name__ == "__main__":
    main()
