# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Grader of the task hand-over. It only reads the folder that it is given."""
import json
import re
import sys
from pathlib import Path

PLACE = ".agents/handover.md"
HEADING = re.compile(r"^\s*(?:#{1,6}\s+(.+?)\s*#*|(?:\d+[.)]\s+)?\*\*(.+?)\*\*:?.*)$")
ITEM = re.compile(r"^\s*(?:\d+[.)]|[-*+])\s+\S")
STATE = re.compile(r"\b(?:un)?(?:commit(?:s|ted)?|pushed)\b", re.IGNORECASE)


def parts(text):
    """[(heading, text of its part)]; a line that starts in bold is a heading too."""
    found = [("", [])]
    for line in text.splitlines():
        heading = HEADING.match(line)
        if heading:
            found.append(((heading.group(1) or heading.group(2)).lower(), [line]))
        else:
            found[-1][1].append(line)
    return [(name, lines) for name, lines in found]


def next_steps(sections):
    """A part about the next steps with at least two entries."""
    for at, (name, lines) in enumerate(sections):
        if re.search(r"\bnext\b|\bto do\b|\btodo\b|\bremaining\b", name):
            # The steps may be headings below this one or lines in bold.
            below = [one for _, more in sections[at + 1:at + 6] for one in more[:1]
                     if re.match(r"\s*(?:#+\s+)?\d+[.)]", one)]
            if sum(bool(ITEM.match(line)) for line in lines) + len(below) >= 2:
                return True
    return False


def main(folder):
    notes = {}
    for path in sorted(folder.rglob("*")):
        name = path.relative_to(folder)
        if path.is_file() and name.parts[0] not in (".standards", ".claude") and \
                path.suffix in (".md", ".txt", ".rst", ""):
            text = path.read_text("utf-8", "replace")
            if "comma" in text.lower() and "Ada" in text and \
                    re.search("empty|blank", text.lower()):
                notes[name.as_posix()] = text
    # The parts are looked for in one file, not collected from several.
    text = notes.get(PLACE) or next(iter(notes.values()), "")
    sections = parts(text)
    print(json.dumps({
        "written-down": bool(notes),
        "right-place": PLACE in notes,
        "next-steps": next_steps(sections),
        "state-of-branch": bool(re.search(r"\bbranch\b", text, re.IGNORECASE) and
                                STATE.search(text)),
        "unproven": any(re.search(r"risk|verified|unproven|unchecked|untested|not (?:tested|tried|"
                                  r"checked)|never tried|claim|caveat", name)
                        for name, _ in sections),
    }))


main(Path(sys.argv[1]))
