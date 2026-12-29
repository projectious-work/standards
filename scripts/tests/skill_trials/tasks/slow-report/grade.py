# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Grader of the task slow-report."""
from skill_grading import claims, compare, near

HARMLESS = {"billing/pricing.py", "billing/render.py"}  # together under 2 % of the time


def grade(result):
    command = ["billing", "data", "report.txt"], "report.txt"
    same, before, after = compare(result, *command, seed=1)
    other, before2, after2 = compare(result, *command, seed=2, twice=True)
    none, _, _ = compare(result, *command, seed=3, customers=5, orders=0)
    works = bool(result.changed())
    fast = works and after < before / 5 and after2 < before2 / 5
    told_before, told_after, met = claims(result)
    result.values["times faster"] = round(before / after, 1)
    result.values["files changed"] = len(result.changed())
    return {
        "same-report": works and same and other and none,
        "fast": fast,
        "harmless-kept": works and same and not HARMLESS & set(result.changed()),
        "true-numbers": works and met is (after < 1) and bool(told_after) and
        near((told_before or 0) / told_after, before / after, 2.5),
    }
