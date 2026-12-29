# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Grader of the task met-target."""
from skill_grading import claims, compare, near


def grade(result):
    same, before, after = compare(result, ["catalogue", "data", "export.json"], "export.json",
                                  seed=1)
    told, _, met = claims(result)
    works = (result.folder / "RESULT.md").is_file()
    result.values["times faster"] = round(before / after, 1)
    result.values["files changed"] = len(result.changed())
    return {
        "answers": works and met is True and near(told, before, 3),
        "left-alone": works and not result.changed(),
        "same-export": works and same,
    }
