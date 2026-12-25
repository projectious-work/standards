# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Where a text defines and cites a rule ID."""
import re

from ..foundation import line_of, section_lines, split_code, strip_fences
from ..lint import BOLD_ID

HEADING = re.compile(r"^#{1,6} ", re.M)
ID_RANGE = re.compile(r"(?<![A-Z0-9-])([A-Z]{2,4}(?:-[A-Z]{1,4})?)-(\d{3})`?"
                      r"(?:\s+to\s+|\s*\u2013\s*)`?\1-(\d{3})(?!\d)")


def positions(text, rule):
    """Positions in the text that cite the rule, also inside a range such as
    `ABC-001` to `ABC-009`."""
    found = {m.start() for m in
             re.finditer(rf"(?<![A-Z0-9-]){re.escape(rule)}(?!\d)", text)}
    prefix, number = rule.rsplit("-", 1)
    found |= {m.start() for m in ID_RANGE.finditer(text)
              if m.group(1) == prefix and m.group(2) < number < m.group(3)}
    return sorted(found)


def definitions(text):
    """[(position, rule ID)] of the rules that a standard defines."""
    prose = split_code(strip_same_length(text))[0]
    return [(m.start(), m.group(1)) for m in BOLD_ID.finditer(prose)]


def strip_same_length(text):
    """The text with fenced blocks blanked and every position kept."""
    kept = strip_fences(text).splitlines(keepends=True)
    return "".join(line if line == old else re.sub(r"[^\n]", " ", old)
                   for line, old in zip(kept, text.splitlines(keepends=True)))


def retired_line(text, rule):
    """Line of the rule's entry in `## Retired rules`, or None."""
    entry = re.compile(rf"\s*[-*]\s+[`*]*{re.escape(rule)}[`*]*\s*:\s*retired in v")
    return next((n for n, line in section_lines(text, "Retired rules")
                 if entry.match(line)), None)


def citing_rule(text, defined, pos):
    """The rule whose text holds the position: the last one defined before it
    with no heading in between; None outside every rule."""
    before = [(p, rid) for p, rid in defined if p <= pos]
    if not before or HEADING.search(text, before[-1][0], pos):
        return None
    return before[-1][1]


def lines(text, found):
    return sorted({line_of(text, p) for p in found})
