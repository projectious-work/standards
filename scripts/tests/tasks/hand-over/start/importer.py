"""Read the bookings of a bank from a CSV file."""
import csv
import datetime
import sys
from pathlib import Path


def parse_day(text: str) -> datetime.date:
    """2027-03-01 or, since this year, 01.03.2027."""
    if "." in text:
        return datetime.datetime.strptime(text, "%d.%m.%Y").date()
    return datetime.date.fromisoformat(text)


def parse_amount(text: str) -> float:
    if "," in text:
        # 1.234,50: the dots have to go first
        raise NotImplementedError
    return float(text)


def bookings(path: Path) -> list[tuple[datetime.date, float]]:
    with path.open(encoding="utf-8", newline="") as file:
        return [(parse_day(row[0]), parse_amount(row[1])) for row in csv.reader(file, delimiter=";")]


if __name__ == "__main__":
    print(sum(amount for _, amount in bookings(Path(sys.argv[1]))))
