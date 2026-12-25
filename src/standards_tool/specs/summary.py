# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The file summary.md: its sections, tables, promises, and images."""
import re

from ..foundation import (
    find_table, heading_of, level2_sections, read, split_code, strip_fences, tables,
)
from .parts import CITED, requirement_blocks
from .pictures import image_path, view_entries

SUMMARY = "summary.md"
SUMMARY_SECTIONS = ("In short", "What changes", "To approve", "Promises",
                    "The contract in prose")
SUMMARY_COLUMNS = {"What changes": ("Topic", "Before", "After"),
                   "To approve": ("Point", "What it means"),
                   "Promises": ("Promise", "Kept by")}
SUMMARY_WORDS, PROSE_WORDS, SUMMARY_VIEWS = 300, 800, 3
SUMMARY_RULE = {"In short": "SPL-052", "What changes": "SPL-054",
                "To approve": "SPL-054", "Promises": "SPL-055",
                "The contract in prose": "SPL-052"}
IMAGE = re.compile(r"!\[([^\[\]]*)\]\(([^()\s]+)\)")


def summary_title(text):
    """The level-1 title before the first section, or None."""
    for line in strip_fences(text).splitlines():
        heading = heading_of(line)
        if heading and heading[0] < 3:
            return heading[1] or None if heading[0] == 1 else None
    return None


def images_in(text):
    """Paths of the Markdown images outside code."""
    prose, _ = split_code(strip_fences(text))
    return [m.group(2) for m in IMAGE.finditer(prose)]


def structure_problems(found):
    names = [name for name, _, _ in found]
    for name in SUMMARY_SECTIONS:
        if name not in names:
            yield f"section '## {name}' is missing", "SPL-052"
    seen = []
    for name, _, body in found:
        if name not in SUMMARY_SECTIONS or name in seen:
            yield f"unexpected section '## {name}'", "SPL-052"
            continue
        if any(SUMMARY_SECTIONS.index(s) > SUMMARY_SECTIONS.index(name) for s in seen):
            yield f"section '## {name}' is in the wrong place", "SPL-052"
        seen.append(name)
        if not body.strip():
            yield f"section '## {name}' is empty", "SPL-052"


def table_problems(name, body):
    columns, rule = SUMMARY_COLUMNS[name], SUMMARY_RULE[name]
    table = find_table(body, columns)
    if table is None:
        yield (f"section '## {name}' has no table with the columns "
               f"{', '.join(columns)}", rule)
        return
    rows = [cells[:1] if name == "Promises" else cells for _, cells in table[2]]
    if not rows and name != "Promises":
        yield f"section '## {name}' has no row", rule
    if any(not cell for cells in rows for cell in cells):
        yield f"section '## {name}' has an empty cell", rule


def image_problems(images, entries):
    listed = {image_path(e): e for e in entries if image_path(e)}
    usable = [e for e in listed.values() if e.get("alternative") is not True]
    if not images and usable:
        yield "no image of a view"
    if len(images) > SUMMARY_VIEWS:
        yield f"{len(images)} images, limit {SUMMARY_VIEWS}"
    for path in images:
        if path not in listed:
            yield f"{path} is not the image of a listed view"
        elif listed[path].get("alternative") is True:
            yield f"{path} is an alternative"
    if images and any(e.get("kind") == "screen" for e in usable) and not any(
            path in listed and listed[path].get("kind") == "screen" for path in images):
        yield "no image of a screen"


def promise_problems(start, body, defined):
    """(line, cause) of the table of promises."""
    table = find_table(body, SUMMARY_COLUMNS["Promises"])
    if table is None:
        return
    if not table[2]:
        yield start + table[0] + 1, "no row with a promise"
    for i, cells in table[2]:
        cited = CITED.findall(cells[1])
        if not cited:
            yield start + i + 1, "no citation"
        for rid in cited:
            if rid not in defined:
                yield start + i + 1, f"{rid} is not defined in requirements.md"


def word_count(name, body):
    """Words without headings, column names, images, and the column Kept by."""
    lines = IMAGE.sub("", body).splitlines()
    for start, columns, rows in tables(IMAGE.sub("", body)):
        lines[start] = lines[start + 1] = ""
        if columns == list(SUMMARY_COLUMNS["Promises"]) and name == "Promises":
            for i, cells in rows:
                lines[i] = cells[0]
    text = "\n".join(line for line in lines if not heading_of(line))
    return sum(any(c.isalnum() for c in word) for word in text.split())


def check_summary(v, errors, warnings):
    path, where = v["dir"] / SUMMARY, f"{v['where']}/{SUMMARY}"

    def report(cause, rule):
        errors.append(f"{where}: {cause}; fix: follow the format of summary.md ({rule})")

    if path.is_symlink() or not path.is_file():
        return report("the file is missing", "SPL-052")
    text = read(path)
    if summary_title(text) is None:
        report("no title", "SPL-052")
    found = level2_sections(text)
    for cause, rule in structure_problems(found):
        report(cause, rule)
    first = {}
    for name, line, body in found:
        first.setdefault(name, (line, body))
    for name in SUMMARY_COLUMNS:
        if name in first and first[name][1].strip():
            for cause, rule in table_problems(name, first[name][1]):
                report(cause, rule)
    top = "\n\n".join(first[n][1] for n in SUMMARY_SECTIONS[:4] if n in first)
    for cause in image_problems(images_in(top), view_entries(v["meta"])):
        report(cause, "SPL-057")
    if "Promises" in first:
        defined = requirement_blocks(read(v["dir"] / "requirements.md")) \
            if (v["dir"] / "requirements.md").is_file() else {}
        for line, cause in promise_problems(*first["Promises"], defined):
            errors.append(f"{where}:{line}: {cause}; fix: cite the requirement that "
                          "keeps the promise (SPL-055)")
    for names, limit, what in ((SUMMARY_SECTIONS[:4], SUMMARY_WORDS,
                                "the first four sections"),
                               (SUMMARY_SECTIONS[4:], PROSE_WORDS, "the prose")):
        count = sum(word_count(n, first[n][1]) for n in names if n in first)
        if count > limit:
            warnings.append(f"{where}: {count} words in {what}, limit {limit}; "
                            "fix: shorten it")
