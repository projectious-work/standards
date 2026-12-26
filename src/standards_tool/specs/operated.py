# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Switches and tasks in summary.md, which the reader of the page can change."""
import re

from ..foundation import tables
from .outline import IMAGE, level3_sections, listed_items, listed_problems
from .rulebook import PART_COLUMNS

SWITCH_ITEMS = ("Key", "Starts", "Removed")
SWITCH_KEY = re.compile(r"`([a-z][a-z0-9-]*)`")
TASK_COLUMNS = ("Now", "Next", "Later", "Not")


def board_place(book, sections):
    """The place of the board among the tables of its section in summary.md, or None."""
    name = book["blocks"]["priority"]["name"] if "priority" in book["blocks"] else None
    body = next((body for title, body in sections if title == name), "")
    return next((n for n, (_, columns, _) in enumerate(tables(body))
                 if columns == list(PART_COLUMNS["priority"])), None)


def switches_in(body):
    """The switches of a section: name, text, pictures as [(alt, path)] for off and
    on, their list as [[name, value]], and from it key, whether it starts on, and when
    it is removed."""
    found = []
    for name, text in level3_sections(body)[1]:
        words, items, loose = listed_items(text)
        told = "\n".join(words)
        values = {label: value for label, value in reversed(items)}
        key = SWITCH_KEY.fullmatch(values.get("Key", ""))
        found.append({
            "name": name, "text": IMAGE.sub("", told).strip(), "items": items, "loose": loose,
            "images": [m.groups() for m in IMAGE.finditer(told)],
            "key": key and key.group(1), "on": values.get("Starts") == "on",
            "removed": values.get("Removed", "")})
    return found


def switch_problems(body, listed, taken):
    """Problems of the part flags. listed: {file: view}; taken: the ids of the values."""
    switches, keys = switches_in(body), set(taken)
    if not 1 <= len(switches) <= 8:
        yield f"{len(switches)} switches, one to eight are needed"
    for switch in switches:
        labels, values = [k for k, _ in switch["items"]], dict(map(tuple, switch["items"]))
        causes = [] if switch["text"] else ["no paragraph"]
        if len(switch["images"]) != 2:
            causes.append(f"{len(switch['images'])} images, two are needed")
        misplaced = [k for n, k in enumerate(SWITCH_ITEMS) if labels[n:n + 1] != [k]]
        causes += [f"item '{k}' is missing or in the wrong place"
                   for k in misplaced or labels[len(SWITCH_ITEMS):]]
        if "Key" in values and not switch["key"]:
            causes.append(f"'{values['Key'].strip('`')}' is no key")
        elif switch["key"] in keys:
            causes.append(f"key '{switch['key']}' is there twice")
        if values.get("Starts", "on") not in ("on", "off"):
            causes.append("'Starts' is not on or off")
        keys.add(switch["key"])
        yield from (f"switch '{switch['name']}': {cause}" for cause in causes)
        screens = {f: e for f, e in listed.items() if e.get("kind") == "screen"}
        yield from listed_problems([path for _, path in switch["images"]], screens)


def task_problems(rows):
    """Problems of the rows [task, why, column] of the part priority."""
    if rows and not 5 <= len(rows) <= 20:
        yield f"{len(rows)} tasks, five to twenty are needed"
    seen_tasks = set()
    for n, (task, _, column) in enumerate(rows, 1):
        if column and column not in TASK_COLUMNS:
            yield f"row {n}: unknown column '{column}'"
        if task and task in seen_tasks:
            yield f"task '{task}' is there twice"
        seen_tasks.add(task)
