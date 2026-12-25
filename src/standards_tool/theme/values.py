# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Which values a theme may hold: only whole values of a fixed form."""
import re

ROLES = ("ground", "surface", "ink", "heading", "soft", "line", "accent", "accent-soft",
         "on-accent-soft", "good", "good-soft", "warn", "warn-soft", "bad", "bad-soft",
         "code-ground", "code-ink", "link", "series-1", "series-2", "series-3")
GROUNDS = ("ground", "surface")
# (roles of a text or a mark, roles below it, least contrast)
CONTRAST = (
    (("ink", "heading", "soft", "link", "good", "warn", "bad"), GROUNDS, 4.5),
    (("on-accent-soft", "link"), ("accent-soft",), 4.5),
    (("code-ink",), ("code-ground",), 4.5), (("good",), ("good-soft",), 4.5),
    (("warn",), ("warn-soft",), 4.5), (("bad",), ("bad-soft",), 4.5),
    (("accent", "series-1", "series-2", "series-3"), GROUNDS, 3.0))
COLOR = re.compile(r"#[0-9a-f]{6}")   # all patterns: use fullmatch
FAMILY = re.compile(r"[A-Za-z0-9 -]{1,60}")
WEIGHT = re.compile(r"[1-9]00( [1-9]00)?")
RADIUS = re.compile(r"[0-9]{1,2}px")
FONTS = ("heading", "body", "code")


def fits(pattern):
    return lambda value: isinstance(value, str) and bool(pattern.fullmatch(value))


def pair(test):
    return lambda value: isinstance(value, list) and len(value) == 2 and \
        all(map(test, value))


def families(value):
    return isinstance(value, list) and 0 < len(value) <= 9 and \
        all(map(fits(FAMILY), value))


def line_of_text(value):
    return isinstance(value, str) and 0 < len(value.strip()) and len(value) <= 200 and \
        value.isprintable()


def short_name(value):
    return line_of_text(value) and len(value) <= 60


def table_problems(name, table, needed, optional=()):
    """Problems of a table: needed and optional are {field: test}."""
    if not isinstance(table, dict):
        yield f"'{name}' is no table"
        return
    where, forms = f"{name}." if name else "", {**needed, **dict(optional)}
    for field, value in table.items():
        if field not in forms:
            yield f"unknown field '{where}{field}'"
        elif not forms[field](value):
            yield f"'{where}{field}': {str(value)[:60]!r} has the wrong form"
    for field in needed:
        if field not in table:
            yield f"role '{field}' is missing" if name == "color" else \
                f"field '{where}{field}' is missing"


def value_problems(data):
    """What is wrong with the values of a theme."""
    def anything(_):
        return True
    yield from table_problems("", data, {
        "schema": lambda v: v == 1 and type(v) is int, "name": short_name,
        "radius": fits(RADIUS), "font": anything, "color": anything},
        {"typeface": anything, "logo": anything})
    if "font" in data:
        yield from table_problems("font", data["font"], {
            **dict.fromkeys(FONTS, families),
            "heading_weight": lambda v: type(v) is int and v in range(400, 801, 100)})
    if "color" in data:
        yield from table_problems("color", data["color"],
                                  dict.fromkeys(ROLES, pair(fits(COLOR))))
    faces = data.get("typeface", [])
    if not isinstance(faces, list) or len(faces) > 12:
        yield "'typeface' is no list of at most 12 tables"
        faces = []
    for face in faces:
        yield from table_problems("typeface", face, {
            "family": fits(FAMILY), "weight": fits(WEIGHT), "file": line_of_text})
    if "logo" in data:
        yield from table_problems("logo", data["logo"], {
            "file": pair(line_of_text), "alt": line_of_text})


def brightness(color):
    """Relative luminance (WCAG 2.2)."""
    parts = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    red, green, blue = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
                        for c in parts)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast_problems(colors):
    for texts, grounds, least in CONTRAST:
        for text in texts:
            for ground in grounds:
                for i, mode in enumerate(("light", "dark")):
                    low, high = sorted(brightness(colors[r][i]) for r in (text, ground))
                    ratio = (high + 0.05) / (low + 0.05)
                    if ratio < least:
                        shown_ratio = int(ratio * 100) / 100   # never rounded up to the limit
                        yield (f"{text} on {ground} has the contrast {shown_ratio}, at least "
                               f"{least} is needed ({mode})")
