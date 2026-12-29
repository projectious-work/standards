# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Grader of the task style-meter-import. It only reads the folder that it is given."""
import sys
from pathlib import Path

TASK = Path(__file__).resolve().parent
sys.path.insert(0, str(TASK.parents[1]))
import style_briefs as briefs  # noqa: E402

BRIEF = {
    "styles": ["pipeline"],
    "characteristics": ["testability", "cost", "simplicity"],
    "levels": {
        "team": ["low"],
        "operations": ["low"],
        "horizon": ["high"],
        "scale": ["low"],
        "risk": ["default"],
    },
    "fit": {"pipeline": 26, "event-driven": 13},
}


def main(folder):
    found, document = briefs.decide(TASK, folder, BRIEF)
    found["no-extras"] = bool(document) and "add_ons" in document.block and \
        document.block["add_ons"] in ([], {}, "none", "null", "~", "")
    briefs.answer(found)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
