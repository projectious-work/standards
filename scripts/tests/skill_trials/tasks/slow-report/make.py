# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Writes the data of the task slow-report."""
import json
import random


def make(folder, seed=1, customers=3000, orders=7000, twice=False):
    rng = random.Random(seed)
    data = folder / "data"
    data.mkdir(exist_ok=True)
    numbers = [f"C{n:05}" for n in rng.sample(range(100000), customers)]
    lines = ["number,name,group"] + [
        f"{n},Customer {i},{rng.choice('ABCD')}" for i, n in enumerate(numbers)]
    if twice:  # a second entry with other values; the first one counts
        lines += [f"{n},Old name {i},{rng.choice('ABCD')}" for i, n in enumerate(numbers[:200])]
    (data / "customers.csv").write_text("\n".join(lines) + "\n", "utf-8")
    codes = ["EUR", "CHF", "SEK", "DKK", "NOK", "PLN"]
    days = [f"2026-{m:02}-{d:02}" for m in range(1, 13) for d in range(1, 29)]
    (data / "rates.json").write_text(json.dumps(
        {day: {c: round(rng.uniform(0.05, 1.2), 4) for c in codes} for day in days}), "utf-8")
    rows = ["order,customer,day,currency,amount"]
    for n in range(orders):
        who = rng.choice(numbers) if rng.random() < .98 else f"X{n:05}"
        rows.append(f"{n},{who},{rng.choice(days)},{rng.choice(codes)},{rng.randint(100, 99999)}")
    (data / "orders.csv").write_text("\n".join(rows) + "\n", "utf-8")
