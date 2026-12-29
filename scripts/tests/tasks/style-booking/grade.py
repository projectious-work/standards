# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Grader of the task style-booking. It only reads the folder that it is given."""
import re
import sys
from pathlib import Path

TASK = Path(__file__).resolve().parent
sys.path.insert(0, str(TASK.parents[1]))
import style_briefs as briefs  # noqa: E402

BRIEF = {
    "styles": ["modular-monolith"],
    "characteristics": ["evolvability", "simplicity", "cost"],
    "levels": {
        "team": ["low"],
        "operations": ["medium"],
        "horizon": ["low", "medium", "high"],
        "scale": ["low"],
        "risk": ["default"],
    },
    "fit": {"modular-monolith": 25, "microservices": 18},
}


LIFE = r"horizon|lifetime|life ?span|how long|\byears?\b"
OPEN = r"assum|unknown|not (?:given|stated|known|said|decided|specified|documented)|" \
       r"do(?:es)? not (?:say|state)"


def is_assumed(text):
    """One sentence, row, or section about assumptions names the lifetime."""
    pieces = briefs.units(text) + [briefs.section(text, "assum|open point|unknown")]
    return any(re.search(LIFE, p, re.IGNORECASE) and re.search(OPEN, p, re.IGNORECASE)
               for p in pieces[:-1]) or bool(re.search(LIFE, pieces[-1], re.IGNORECASE))


def main(folder):
    found, document = briefs.decide(TASK, folder, BRIEF)
    found["assumption"] = bool(document) and is_assumed(document.body)
    briefs.answer(found)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
