"""Read, check, and write the readings of the night."""
import csv
import sys


def read(path):
    with open(path, encoding="utf-8") as file:
        yield from csv.DictReader(file)


def check(rows):
    return (row for row in rows if row["value"].isdigit())


if __name__ == "__main__":
    for row in check(read(sys.argv[1])):
        print(row)
