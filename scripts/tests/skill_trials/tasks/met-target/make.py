# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Writes the data of the task met-target."""
import random


def make(folder, seed=1, articles=4000):
    rng = random.Random(seed)
    data = folder / "data"
    data.mkdir(exist_ok=True)
    words = "lamp chair table shelf rug clock vase mirror stool bench".split()
    rows = ["number;name;parent;cents"]
    for n in range(articles):
        parent = "" if n < 40 else str(rng.randrange(40))
        rows.append(f"{n};{rng.choice(words)} {rng.randint(1, 99)};{parent};{rng.randint(99, 99999)}")
    (data / "articles.csv").write_text("\n".join(rows) + "\n", "utf-8")
