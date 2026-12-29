# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Grader of the task style-growth. It only reads the folder that it is given."""
import re
import sys
from pathlib import Path

TASK = Path(__file__).resolve().parent
sys.path.insert(0, str(TASK.parents[1]))
import style_briefs as briefs  # noqa: E402

BRIEF = {
    "styles": ["service-based"],
    "characteristics": ["deployability", "evolvability", "fault tolerance"],
    "levels": {
        "team": ["medium"],
        "operations": ["medium"],
        "horizon": ["medium"],
        "scale": ["low"],
        "risk": ["default"],
    },
    "fit": {"service-based": 24, "microservices": 29},
}


OLD = "docs/adrs/0002-architecture-style.md"


def replaces_the_old_one(folder, document):
    """A new ADR says that it replaces 0002, and 0002 still says what was decided then."""
    old, _ = briefs.front_matter(briefs.read(folder / OLD))
    block = old.get("architecture")
    return briefs.is_adr(document.name) and not (TASK / "start" / document.name).exists() and \
        re.search(r"(?:supersed|replac)\w*\W.{0,80}0002|0002.{0,80}(?:supersed|replac)",
                  " ".join(document.text.split()), re.IGNORECASE) is not None and \
        isinstance(block, dict) and block.get("style") == "modular-monolith"


def main(folder):
    found, document = briefs.decide(TASK, folder, BRIEF)
    found["history"] = bool(document) and replaces_the_old_one(folder, document)
    found["difference"] = bool(document) and all(briefs.has_number(document.body, n)
                                                 for n in (11, 16))
    briefs.answer(found)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
