# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Requirements and their citations in the Markdown files of a version."""
import re

from ..foundation import heading_of, strip_fences
from .landscape import REQUIREMENT

LIST_ITEM = re.compile(r"(\s*)(?:[-*+]|[0-9]{1,9}[.)])\s+")
DEFINED = re.compile(rf"(\s*(?:[-*+]|[0-9]{{1,9}}[.)])\s+|\s*\|\s*| {{0,3}})"
                     rf"\*\*({REQUIREMENT.pattern})\*\*")
CITED = re.compile(rf"`({REQUIREMENT.pattern})`")
RANGE = re.compile(rf"`({REQUIREMENT.pattern})`(?:\s+to\s+`({REQUIREMENT.pattern})`)?")

OPEN_POINTS = ("Point", "Who decides", "By when")


def unnumbered(heading):
    """The heading without a section number, as in '11. Risks'."""
    return re.sub(r"^[0-9]+(?:\.[0-9]+)*\.? +", "", heading)


def requirement_blocks(text):
    """{ID: text} of the requirements, each run of white space read as one
    space. A definition is an ID in bold as the first text of a list item, a
    paragraph, or a table row."""
    found, current, indent, blank = {}, None, None, True
    for line, source in zip(strip_fences(text).splitlines(), text.splitlines()):
        m = DEFINED.match(line)
        if m and not m.group(1).strip() and not blank:
            m = None  # inside a paragraph
        item = LIST_ITEM.match(line)
        if m:
            current = found.setdefault(m.group(2), [])
            indent = len(item.group(1)) if item else None
            current.append(line[m.end():])
        elif heading_of(line):
            current = None
        elif current is not None and source.strip():
            depth = len(source) - len(source.lstrip())
            if indent is not None and depth <= indent and (blank or item):
                current = None  # the list item has ended
            else:
                current.append(source)
        blank = not line.strip() or line.lstrip().startswith("#")
    return {rid: " ".join(" ".join(parts).split()) for rid, parts in found.items()}


def ids_of_range(first, last, defined):
    """The defined IDs from first to last, or None when it is no range."""
    if first not in defined or last not in defined or first >= last or \
            first.split("-")[0] != last.split("-")[0]:
        return None
    return [rid for rid in defined if len(rid) == len(first) and first <= rid <= last]
