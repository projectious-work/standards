"""python3 -m billing <folder with the data> <file for the report>"""
import sys
from pathlib import Path

from billing.audit import Trail
from billing.directory import Directory
from billing.pricing import discount
from billing.rates import load_rates
from billing.reader import read_orders
from billing.render import render


def main(data, target):
    directory = Directory.load(data / "customers.csv")
    rates = load_rates(data)
    trail = Trail()
    lines = []
    for order in read_orders(data / "orders.csv"):
        customer = directory.find(order.customer)
        if customer is None:
            trail.skipped(order)
            continue
        euros = order.amount * rates(order.day, order.currency)
        euros -= discount(customer.group, euros)
        trail.booked(order, euros)
        lines.append((customer, order, round(euros, 2)))
    target.write_text(render(lines, trail), encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
