# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Whether a drawing can be drawn readably: places, lines, and room for text.

A place is a cell (column, row). Nothing here measures a typeface, so the same
drawing gives the same answer everywhere.
"""
from ..formats import load_toml
from .fields import (
    BELOW_ROOM, BESIDE_ROOM, LANE_ROOM, MOST, NAME_ROOM, ROWS, TEXT_ROOM, TYPE_ROOM,
    broken, entry_problems, line_words, text_width, zone_words,
)


def load_drawing(path, kind, errors):
    """The drawing of a file, or None with its problems in errors."""
    found = []
    try:
        data = load_toml(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError):
        errors.append("not valid TOML")
        return None
    sorts = ("participant", "message") if kind == "sequence" else ("node", "link", "zone")
    drawing = {"kind": kind}
    found += [f"unknown field '{key}'" for key in data if key not in sorts]
    for sort in sorts:
        entries = data.get(sort, [])
        if not isinstance(entries, list) or not all(isinstance(e, dict) for e in entries):
            found.append(f"'{sort}' is no list of tables")
            entries = []
        drawing[sort] = entries
        if len(entries) > MOST[sort] and sort != "participant":
            found.append(f"{len(entries)} {sort}s, limit {MOST[sort]}")
        for n, entry in enumerate(entries, 1):
            found += [f"{sort} {n}: {p}" for p in entry_problems(sort, entry, kind)]
    if not found:
        found = lane_problems(drawing) if kind == "sequence" else grid_problems(drawing)
    errors.extend(found)
    return None if found else drawing


def room_problems(name, text, room):
    width, most = room
    lines = broken(text, width)
    long = [w for w in text.split() if text_width(w) > width]
    if long:
        return [f"word '{long[0]}' is longer than its line"]
    return [f"'{name}' needs {len(lines)} lines, there is room for {most}"] \
        if len(lines) > most else []


def box_problems(box):
    return [p for text, room in ((box["name"], NAME_ROOM), (box.get("type", ""), TYPE_ROOM),
                                 (box.get("text", ""), TEXT_ROOM))
            for p in room_problems(box["id"], text, room)]


def reference_problems(sort, entries, boxes, own):
    """IDs that are there twice, and ends of a line that do not exist."""
    seen, found = set(), []
    for box in boxes:
        if box["id"] in seen:
            found.append(f"id '{box['id']}' is there twice")
        seen.add(box["id"])
    for n, line in enumerate(entries, 1):
        found += [f"{sort} {n}: unknown node '{line[end]}'" for end in ("from", "to")
                  if line[end] not in seen]
        if line["from"] == line["to"] and not own:
            found.append(f"{sort} {n}: from and to are the same")
    return found


def lane_problems(drawing):
    boxes, lines = drawing["participant"], drawing["message"]
    found = [] if 2 <= len(boxes) <= MOST["participant"] else \
        [f"{len(boxes)} participants, two to six are needed"]
    found += reference_problems("message", lines, boxes, True)
    for box in boxes:
        found += box_problems(box)
    if found:
        return found
    place = {box["id"]: i for i, box in enumerate(boxes)}
    for line in lines:
        lanes = max(abs(place[line["from"]] - place[line["to"]]), 1)
        found += room_problems(f"{line['from']}-{line['to']}", line_words(line),
                               (LANE_ROOM[0] * lanes, LANE_ROOM[1]))
    return found


def rows_of_box(box):
    return range(box["row"], box["row"] + box.get("height", 1))


def middle(rows):
    return rows[(len(rows) - 1) // 2]


def route(a, b):
    """The way of a line from box a to box b: its sort, the row or column it
    starts in, and the row it ends in."""
    if a["column"] == b["column"]:
        return "below", a["column"], None
    shared = [r for r in rows_of_box(a) if r in rows_of_box(b)]
    if shared:
        return "beside", middle(shared), middle(shared)
    return "corner", middle(rows_of_box(a)), middle(rows_of_box(b))


def cells_crossed(a, b):
    sort, start, _ = route(a, b)
    if sort == "below":
        low, high = sorted((a, b), key=lambda box: box["row"])
        return [(start, r) for r in range(rows_of_box(low)[-1] + 1, high["row"])]
    side = 1 if b["column"] > a["column"] else -1
    return [(c, start) for c in range(a["column"] + side, b["column"], side)]


def pieces_of(a, b):
    """The pieces of rows and strips that a line runs over. A row piece is a
    gap or a cell of a row; a strip stands beside a column, on one side. The end of
    a line with a corner has a height of its own in its row, so it shares no piece."""
    sort, start, end = route(a, b)
    if sort == "below":
        low, high = sorted((a, b), key=lambda box: box["row"])
        return {("column", start, r) for r in range(rows_of_box(low)[-1], high["row"])}
    side = 1 if b["column"] > a["column"] else -1
    first, last = sorted((2 * a["column"] + side, 2 * b["column"] - side))
    pieces = {("row", start, x) for x in range(first, last + 1)}
    if sort == "corner":
        low, high = sorted((start, end))
        pieces |= {("strip", b["column"], side, r) for r in range(low, high)}
    return pieces


def text_place(a, b):
    """The gap in which the text of a line stands."""
    sort, start, _ = route(a, b)
    if sort == "below":
        down = b["row"] > a["row"]
        return "below", start, rows_of_box(a)[-1] if down else a["row"] - 1
    return "beside", a["column"] if b["column"] > a["column"] else a["column"] - 1, start


def zone_problems(zones, boxes):
    found, cells = [], []
    for zone in zones:
        (c1, c2), (r1, r2) = zone["columns"], zone["rows"]
        own = {(c, r) for c in range(c1, c2 + 1) for r in range(r1, r2 + 1)}
        found += [f"zones '{name}' and '{zone['name']}' share a cell"
                  for name, taken in cells if own & taken]
        cells.append((zone["name"], own))
        found += room_problems(zone["name"], zone_words(zone), (22 * (c2 - c1 + 1), 2))
        for box in boxes:
            inside = [(box["column"], r) in own for r in rows_of_box(box)]
            if any(inside) and not all(inside):
                found.append(f"'{box['id']}' lies only partly in zone '{zone['name']}'")
    return found


def grid_problems(drawing):
    boxes, lines = drawing["node"], drawing["link"]
    found = [] if boxes else ["0 nodes, at least one is needed"]
    found += reference_problems("link", lines, boxes, False)
    taken = {}
    for box in boxes:
        if rows_of_box(box)[-1] >= ROWS:
            found.append(f"'{box['id']}' ends below row {ROWS - 1}")
        found += box_problems(box)
        for r in rows_of_box(box):
            other = taken.setdefault((box["column"], r), box["id"])
            if other != box["id"]:
                found.append(f"'{other}' and '{box['id']}' share a cell")
                break
    found += zone_problems(drawing["zone"], boxes)
    return found or line_problems(lines, {b["id"]: b for b in boxes}, taken)


def line_problems(lines, boxes, taken):
    found, pairs, texts, pieces = [], set(), {}, []
    for line in lines:
        a, b = boxes[line["from"]], boxes[line["to"]]
        name, pair = f"{a['id']}-{b['id']}", frozenset((a["id"], b["id"]))
        if pair in pairs:
            found.append(f"'{a['id']}' and '{b['id']}' have two links")
            continue
        pairs.add(pair)
        blocked = next((taken[c] for c in cells_crossed(a, b) if c in taken), None)
        if blocked:
            found.append(f"the line from '{a['id']}' to '{b['id']}' runs through "
                         f"'{blocked}'")
        place = text_place(a, b)
        found += room_problems(name, line_words(line),
                               BELOW_ROOM if place[0] == "below" else BESIDE_ROOM)
        if place in texts:
            found.append(f"the texts of {texts[place]} and {name} stand in the same place")
        texts.setdefault(place, name)
        own = pieces_of(a, b)
        found += [f"the lines {other} and {name} run over the same piece"
                  for other, end, theirs in pieces if own & theirs and end != b["id"]]
        pieces.append((name, b["id"], own))
    return found
