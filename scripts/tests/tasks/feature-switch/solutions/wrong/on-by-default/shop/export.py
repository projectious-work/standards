"""Orders as a CSV file."""
import csv
import io

from shop.orders import orders_of


def orders_csv(customer: str) -> str:
    """The orders of one customer with a line of column names."""
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["number", "day", "total"])
    writer.writerows([o.number, o.day, o.total] for o in orders_of(customer))
    return out.getvalue()
