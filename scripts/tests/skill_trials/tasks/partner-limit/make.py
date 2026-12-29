# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Writes the data of the task partner-limit."""
import random


def make(folder, seed=1, articles=100, movements=100000):
    rng = random.Random(seed)
    data = folder / "data"
    data.mkdir(exist_ok=True)
    numbers = [f"A{n:04}" for n in sorted(rng.sample(range(10000), articles))]
    (data / "articles.txt").write_text("\n".join(numbers) + "\n", "utf-8")
    rows = [f"{rng.choice(numbers)} {rng.randint(-9, 12)}" for _ in range(movements)]
    (data / "movements.txt").write_text("\n".join(rows) + "\n", "utf-8")
