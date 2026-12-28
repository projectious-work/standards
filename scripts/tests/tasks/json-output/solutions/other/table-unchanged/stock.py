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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="a CSV file with item and amount")
    parser.add_argument("--json", action="store_true", help="print JSON for other programs")
    args = parser.parse_args()
    items, skipped = load(args.file)
    if args.json:
        note = f"{skipped} lines without a number were skipped"
        out = json.dumps({"format": "stock-list/v1", "status": "partial" if skipped else "ok",
                          "warnings": [note] if skipped else [], "items": dict(items)})
        print(out)
        return
    if skipped:
        print(f"warning: {skipped} lines without a number were skipped")
    for item, amount in items:
        print(f"{item:<20}{amount:>6}")


if __name__ == "__main__":
    main()
