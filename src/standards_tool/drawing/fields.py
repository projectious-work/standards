# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The fields of a drawing, and how its texts break into lines."""
import re, unicodedata

NODE_ID = re.compile(r"[a-z][a-z0-9-]*")
BOX_ROLES = ("person", "main", "outside", "decision")
COLUMNS, ROWS = 5, 8
NETWORK_FIELDS = ("protocol", "port", "sign_in", "data")
MOST = {"node": 12, "link": 20, "zone": 4, "participant": 6, "message": 20}
# (characters in a line, lines) of a text by its place
NAME_ROOM, TYPE_ROOM, TEXT_ROOM = (18, 2), (22, 1), (22, 4)
BESIDE_ROOM, BELOW_ROOM, LANE_ROOM = (14, 4), (22, 2), (24, 3)


def text_width(text):
    """Characters of a text; a wide one counts as two."""
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)


def broken(text, width):
    """The lines of a text of at most `width` characters, broken at spaces."""
    lines = []
    for word in text.split():
        if lines and text_width(lines[-1]) + 1 + text_width(word) <= width:
            lines[-1] += " " + word
        else:
            lines.append(word)
    return lines


def line_words(link):
    """The text of a line; a new one says so in its last word."""
    return link["text"] + (" (new)" if link.get("new") else "")


def zone_words(zone):
    """The name of a zone as shown."""
    return zone["name"] + (" (trust boundary)" if zone.get("trust_boundary") else "")


def short_line(limit):
    return lambda value: None if isinstance(value, str) and value.strip() and \
        value.isprintable() and text_width(value) <= limit else \
        (f"has {text_width(value)} characters, limit {limit}"
         if isinstance(value, str) and text_width(value) > limit else "has the wrong form")


def count_of(low, high):
    return lambda value: None if type(value) is int and low <= value <= high else \
        "has the wrong form"


def flag(value):
    return None if type(value) is bool else "has the wrong form"


def one_of(*values):
    return lambda value: None if value in values else "has the wrong form"


def node_id(value):
    return None if isinstance(value, str) and NODE_ID.fullmatch(value) and \
        len(value) <= 40 else "has the wrong form"


def span(limit):
    return lambda value: None if isinstance(value, list) and len(value) == 2 and \
        all(type(x) is int and 0 <= x < limit for x in value) and \
        value[0] <= value[1] else "has the wrong form"


BOX = {"id": node_id, "name": short_line(36), "type": short_line(22), "new": flag,
       "source": short_line(200)}
FORMS = {
    "node": {**BOX, "text": short_line(70), "column": count_of(0, COLUMNS - 1),
             "row": count_of(0, ROWS - 1), "height": count_of(1, ROWS), "role": one_of(*BOX_ROLES)},
    "link": {"from": node_id, "to": node_id, "text": short_line(40), "both": flag, "new": flag,
             "source": short_line(200), **dict.fromkeys(NETWORK_FIELDS, short_line(60))},
    "zone": {"name": short_line(36), "columns": span(COLUMNS), "rows": span(ROWS),
             "trust_boundary": flag},
    "participant": {**BOX, "role": one_of(*BOX_ROLES[:3])},
    "message": {"from": node_id, "to": node_id, "text": short_line(60), "reply": flag,
                "new": flag, "source": short_line(200)}}
NEEDED = {"node": ("id", "name", "column", "row"), "link": ("from", "to", "text"),
          "zone": ("name", "columns", "rows"), "participant": ("id", "name"),
          "message": ("from", "to", "text")}


def entry_problems(sort, entry, kind):
    """What is wrong with the fields of one entry."""
    form = FORMS[sort]
    network = sort == "link" and kind == "network"
    for field, value in entry.items():
        if field not in form or field in NETWORK_FIELDS and not network:
            yield f"unknown field '{field}'"
        elif problem := form[field](value):
            yield f"field '{field}' {problem}"
    for field in (*NEEDED[sort], *(NETWORK_FIELDS if network else ())):
        if field not in entry:
            yield f"field '{field}' is missing"
