# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The file summary.md: a section for each part of the page, and the promises."""
import re

from ..foundation import (
    fence_count, find_table, heading_of, level2_sections, read, rows_of, split_code, strip_fences, tables,
)
from .parts import CITED, OPEN_POINTS, requirement_blocks, unnumbered
from .pictures import view_entries
from .rulebook import FREE_PARTS, KNOWN_PARTS, PART_COLUMNS, present_parts, reason_words

SUMMARY = "summary.md"
FIRST, PROMISES, PROSE = "In short", "Promises", "The contract in prose"
PROMISE_COLUMNS = ("Promise", "Kept by")
APPROVE = "To approve"   # the name of the part decide in versions frozen before the rulebook
SECTION_WORDS, PROSE_WORDS, LOOK_VIEWS = 200, 800, 3
STEP_STATES = ("done", "in progress", "not started", "stopped")
OPTION_ITEM = re.compile(r"[-*+] +([^:]+): +(\S.*)")
PLACE = re.compile(r".+:[1-9][0-9]*")
STEP = re.compile(r"Step ([1-9][0-9]*): \S.*")
STEP_NAMED = re.compile(r"Step ([1-9][0-9]*)(?![0-9])")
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


def level3_sections(body):
    """[(heading, body)] of the level-3 headings, and the text before them."""
    lines, plain = body.splitlines(), strip_fences(body).splitlines()
    heads = [i for i, line in enumerate(plain) if (h := heading_of(line)) and h[0] == 3]
    ends = [*heads[1:], len(lines)]
    return "\n".join(lines[:heads[0] if heads else len(lines)]), [
        (heading_of(lines[i])[1], "\n".join(lines[i + 1:end])) for i, end in zip(heads, ends)]


def options_in(body):
    """The options of a section: name, recommended, text, its list as
    [(name, value)], and from it for, against, and the other criteria."""
    found = []
    for name, text in level3_sections(body)[1]:
        items, words, loose = [], [], False
        for line in text.splitlines():
            m = OPTION_ITEM.fullmatch(line)
            if m:
                items.append([m.group(1).strip(), m.group(2)])
            elif re.match(r"[-*+] ", line):
                loose = True
                items.append(["", line[2:].strip()])
            elif items and line.strip():
                items[-1][1] += " " + line.strip()
            else:
                words.append(line)
        chosen = name.endswith("(recommended)")
        found.append({
            "name": name.removesuffix("(recommended)").strip(), "recommended": chosen,
            "text": IMAGE.sub("", "\n".join(words)).strip(), "body": "\n".join(words).strip(),
            "for": [t for k, t in items if k == "For"],
            "against": [t for k, t in items if k == "Against"],
            "criteria": [(k, t) for k, t in items if k not in ("For", "Against")],
            "items": items, "loose": loose})
    return found


def option_problems(body):
    options = options_in(body)
    if not 2 <= len(options) <= 4:
        yield f"{len(options)} options, two to four are needed"
    chosen = sum(o["recommended"] for o in options)
    if options and chosen != 1:
        yield f"{chosen} recommended options, one is needed"
    for o in options:
        causes = [("no paragraph", not o["text"]), ("no list", not o["items"] or o["loose"]),
                  ("no point for", o["items"] and not o["for"]),
                  ("no point against", o["items"] and not o["against"]),
                  ("other criteria than the first option", [k for k, _ in o["criteria"]]
                   != [k for k, _ in options[0]["criteria"]])]
        yield from (f"option '{o['name']}': {cause}" for cause, wrong in causes if wrong)


def place_problems(body):
    places = level3_sections(body)[1]
    if not places:
        yield "no place: a level-3 heading with <file>:<line> is missing"
    for name, text in places:
        rest = "\n".join(k for k in strip_fences(text).splitlines() if k.strip())
        causes = [("does not end with :<line>", not PLACE.fullmatch(name.strip("`"))),
                  ("has no fenced code", strip_fences(text) == text),
                  ("has no text", not rest)]
        yield from (f"place '{name}' {cause}" for cause, wrong in causes if wrong)


def summary_sections(book, meta):
    """{heading: part or None} that summary.md of a version has, in order."""
    names = {FIRST: None}
    for part in present_parts(book, meta):
        if part in PART_COLUMNS or part in FREE_PARTS:
            names[book["blocks"][part]["name"]] = part
    return {**names, PROMISES: None, PROSE: None}


def structure_problems(found, book, meta):
    wanted, why = summary_sections(book, meta), present_parts(book, meta)
    names, order = [name for name, _, _ in found], list(wanted)
    absent = {b["name"]: KNOWN_PARTS[i][1] for i, b in book["blocks"].items()
              if (i in PART_COLUMNS or i in FREE_PARTS) and i not in why}
    for name, part in wanted.items():
        if name not in names:
            reason = f", because {reason_words(why[part])}" if part else ""
            yield f"section '{name}' is missing{reason}", "SPL-052"
    seen = []
    for name, _, body in found:
        if name in absent:
            yield (f"section '{name}' is there, but question '{absent[name]}' is answered "
                   "with no", "SPL-066")
            continue
        if name not in wanted or name in seen:
            yield f"unexpected section '{name}'", "SPL-052"
            continue
        if any(order.index(s) > order.index(name) for s in seen):
            yield f"section '{name}' is in the wrong place", "SPL-052"
        seen.append(name)
        if not body.strip():
            yield f"section '{name}' is empty", "SPL-052"


def table_problems_of(name, part, body):
    """Problems of the table of a part, or of the promises (part None)."""
    columns = PART_COLUMNS[part] if part else PROMISE_COLUMNS
    table = find_table(body, columns)
    if table is None:
        yield f"section '{name}' has no table with the columns {', '.join(columns)}"
        return
    rows = [cells if part else cells[:1] for _, cells in table[2]]
    if not rows and part:
        yield f"section '{name}' has no row"
    if any(not cell for cells in rows for cell in cells):
        yield f"section '{name}' has an empty cell"
    if part == "figures" and rows and not 2 <= len(rows) <= 4:
        yield f"{len(rows)} key figures, two to four are needed"
    if part == "status":
        yield from (f"row {n}: unknown state '{cells[1]}'" for n, cells in enumerate(rows, 1)
                    if cells[1] and cells[1] not in STEP_STATES)
    if part == "incident":
        found = rows_of(body, ("Topic", "Finding")) or []
        topics = [cells[0] for cells in found]
        if any(not cell for cells in found for cell in cells):
            yield f"section '{name}' has an empty cell"
        yield from (f"the table 'Topic, Finding' has no row '{topic}'"
                    for topic in ("Cause", "Effect") if topic not in topics)


def step_problems(rows, points):
    """(file, cause) for steps without a number and open points without a step."""
    steps = [STEP.fullmatch(cells[0]) for cells in rows]
    for n, m in enumerate(steps, 1):
        if not m or int(m.group(1)) != n:
            yield SUMMARY, f"row {n} of the plan does not start with 'Step {n}:'"
    for n, cells in enumerate(points or (), 1):
        named = STEP_NAMED.match(cells[2])
        if not named or int(named.group(1)) > len(steps):
            yield "overview.md", f"open point {n} names no step of the plan"


def no_screen(entries):
    return any(e.get("kind") == "screen" and "none" in e for e in entries)


def image_problems(body, entries):
    """Problems of the pictures in the part look."""
    images = images_in(body)
    listed = {e.get("file"): e for e in entries if isinstance(e.get("file"), str)}
    if not images and no_screen(entries) and fence_count(body) == 1:
        return
    if not 1 <= len(images) <= LOOK_VIEWS:
        yield (f"{len(images)} images, one to three are needed, or without a screen one "
               "example as fenced code")
    yield from listed_problems(images, listed)
    screens = [f for f, e in listed.items() if e.get("kind") == "screen"
               and e.get("alternative") is not True]
    if images and screens and not set(images) & set(screens):
        yield "no image of a screen"


def listed_problems(images, listed, alternatives=False):
    for path in images:
        if path not in listed:
            yield f"{path} is not the file of a listed view"
        elif listed[path].get("alternative") is True and not alternatives:
            yield f"{path} is an alternative"


def promise_problems(start, body, defined):
    """(line, cause) of the table of promises."""
    table = find_table(body, PROMISE_COLUMNS)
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
        if columns == list(PROMISE_COLUMNS) and name == PROMISES:
            for i, cells in rows:
                lines[i] = cells[0]
    text = "\n".join(line for line in lines if not heading_of(line))
    return sum(any(c.isalnum() for c in word) for word in text.split())


def check_summary(v, book, errors, warnings):
    path, where = v["dir"] / SUMMARY, f"{v['where']}/{SUMMARY}"

    def report(cause, rule):
        errors.append(f"{where}: {cause}; fix: follow the format of summary.md ({rule})")

    if path.is_symlink() or not path.is_file():
        return report("the file is missing", "SPL-052")
    text, entries = read(path), view_entries(v["meta"])
    if summary_title(text) is None:
        report("no title", "SPL-052")
    found = level2_sections(text)
    for cause, rule in structure_problems(found, book, v["meta"]):
        report(cause, rule)
    first = {}
    listed = {e["file"]: e for e in entries if isinstance(e.get("file"), str)}
    for name, line, body in found:
        first.setdefault(name, (line, body))
    for name, part in summary_sections(book, v["meta"]).items():
        body = first[name][1] if name in first else ""
        if not body.strip():
            continue
        if part in PART_COLUMNS or name == PROMISES:
            rule = "SPL-054" if part else "SPL-055"
            problems = list(table_problems_of(name, part, body))
        elif part == "look":
            rule, problems = "SPL-057", list(image_problems(body, entries))
        elif part == "options":
            rule, problems = "SPL-067", list(option_problems(body))
            problems += listed_problems(images_in(body), listed, alternatives=True)
        else:
            rule = "SPL-052"
            problems = list(place_problems(body)) if part == "walkthrough" else []
        for cause in problems:
            report(cause, rule)
        limit, what = (PROSE_WORDS, "the prose") if name == PROSE else \
            (SECTION_WORDS, f"section '{name}'")
        count = word_count(name, body)
        if count > limit:
            warnings.append(f"{where}: {count} words in {what}, limit {limit}; "
                            "fix: shorten it")
    if PROMISES in first:
        defined = requirement_blocks(read(v["dir"] / "requirements.md")) \
            if (v["dir"] / "requirements.md").is_file() else {}
        for line, cause in promise_problems(*first[PROMISES], defined):
            errors.append(f"{where}:{line}: {cause}; fix: cite the requirement that "
                          "keeps the promise (SPL-055)")
    check_steps(v, book, first, errors)


def check_steps(v, book, first, errors):
    plan = first.get(book["blocks"]["milestones"]["name"])
    rows = rows_of(plan[1], PART_COLUMNS["milestones"]) if plan else None
    overview = v["dir"] / "overview.md"
    if rows is None or "milestones" not in present_parts(book, v["meta"]):
        return
    points = next((rows_of(body, OPEN_POINTS) for name, _, body in
                   level2_sections(read(overview) if overview.is_file() else "")
                   if unnumbered(name) == "Open points"), None)
    errors += [f"{v['where']}/{file}: {cause}; fix: number the steps and name one in "
               "'By when' (SPL-067)" for file, cause in step_problems(rows, points)]
