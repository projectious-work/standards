# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Grader of the task style-marketplace. It only reads the folder that it is given."""
import re
import sys
from pathlib import Path

TASK = Path(__file__).resolve().parent
sys.path.insert(0, str(TASK.parents[1]))
import style_briefs as briefs  # noqa: E402

BRIEF = {
    "styles": ["microservices"],
    "characteristics": ["deployability", "scalability", "elasticity"],
    "levels": {
        "team": ["high"],
        "operations": ["high"],
        "horizon": ["high"],
        "scale": ["high"],
        "risk": ["default"],
    },
    "fit": {"microservices": 30, "modular-monolith": 9},
}


OWN = r"independen|on (?:its|their) own|per service|cross-service|another service|" \
      r"other services?\b|\bown (?:database|data|tables?)\b|\breleased alone"
CHECK = r"\btests?\b|check|fail|gate|\blint|fitness|review|scan"


def main(folder):
    found, document = briefs.decide(TASK, folder, BRIEF)
    text = briefs.section(document.body, "governance") if document else ""
    found["governance"] = all(re.search(p, text, re.IGNORECASE) for p in (OWN, CHECK))
    briefs.answer(found)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
