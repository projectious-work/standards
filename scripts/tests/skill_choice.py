#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Does a model choose the right skill from the descriptions alone (ABL-054)?

    python3 scripts/tests/skill_choice.py prompt > prompt.txt
    python3 scripts/tests/skill_choice.py grade answers.json

`prompt` prints the skill descriptions and the sample tasks without the expected
answers. Give it to the model in a session without access to this repository
(ABL-044) and save its JSON answer. `grade` compares and exits 1 on a miss.
"""
import json
import random
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CASES = Path(__file__).resolve().parent / "fixtures" / "skill-choice.toml"
NONE = "none"


def load_skills():
    data = tomllib.loads((ROOT / "standards" / "bundle.toml").read_text("utf-8"))
    return {s["name"]: s["description"] for s in data["skill"] + data["procedure"]}


def load_cases():
    """The cases in a fixed mixed order: the file groups them by skill, and that
    order would give the answers away."""
    cases = tomllib.loads(CASES.read_text("utf-8"))["case"]
    random.Random(1).shuffle(cases)
    return cases


def prompt(skills, cases):
    lines = ["Below are the skills an agent can load, and tasks from users. For each task,",
             f'name the one skill to load first, or "{NONE}" if none fits. Judge only by the',
             "descriptions. Answer with one JSON object that maps each task number to a",
             'skill name, for example {"1": "' + NONE + '"}, and nothing else.', "", "Skills:"]
    lines += [f"- {name}: {text}" for name, text in skills.items()]
    lines += ["", "Tasks:"]
    lines += [f"{i}. {case['task']}" for i, case in enumerate(cases, 1)]
    return "\n".join(lines) + "\n"


def grade(cases, answers):
    """The misses as (number, task, expected, chosen); chosen is None without an answer."""
    return [(i, c["task"], c["expect"], answers.get(str(i)))
            for i, c in enumerate(cases, 1) if answers.get(str(i)) != c["expect"]]


def main(argv):
    if argv == ["prompt"]:
        sys.stdout.write(prompt(load_skills(), load_cases()))
        return 0
    if len(argv) == 2 and argv[0] == "grade":
        try:
            answers = json.loads(Path(argv[1]).read_text("utf-8"))
        except (OSError, ValueError) as err:
            print(f"skill-choice: cannot read {argv[1]}: {err}", file=sys.stderr)
            return 2
        if not isinstance(answers, dict):
            print("skill-choice: the answer is not a JSON object", file=sys.stderr)
            return 2
        cases = load_cases()
        misses = grade(cases, answers)
        for i, task, expected, chosen in misses:
            print(f"{i}. {task}\n   expected {expected}, chosen {chosen or 'no answer'}")
        print(f"skill-choice: {len(cases) - len(misses)} of {len(cases)} correct")
        return 1 if misses else 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
