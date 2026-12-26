# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The sections every version has: risks, open points, verification, and more."""
import re

from ..foundation import find_table, level2_sections, read, rows_of, tables
from .parts import OPEN_POINTS, RANGE, ids_of_range, requirement_blocks, unnumbered
from .pictures import check_views
from .rulebook import check_answers
from .summary import SUMMARY, check_summary
from .tuned import check_values

REQUIRED_SECTIONS = {
    "overview.md": ("Goal", "Scope and non-goals", "Success criteria",
                    "Assumptions and dependencies", "Decisions and alternatives",
                    "Risks", "Open points", "Release and rollback"),
    "requirements.md": ("Quality", "Security and data"),
    "journeys.md": ("Verification",)}
RISKS = ("Risk", "Level", "Response")
LEVELS = ("high", "medium", "low")
VERIFICATION = ("Requirements", "Method", "Proof")
METHODS = ("test", "analysis", "inspection", "demonstration")
OR_NONE = {"Risks": RISKS, "Open points": OPEN_POINTS}


def section_body(text, name):
    """The body of the first section with this name, or None."""
    return next((body for heading, _, body in level2_sections(text)
                 if unnumbered(heading) == name), None)


def says_none(body):
    """Whether the first word of a section is None."""
    return bool(re.match(r"\W*None(?![\w-])", body))


def section_problems(name, body):
    """(cause, rule) of one section that exists."""
    if not body.strip():
        yield "is empty", "SPL-058"
        return
    columns = OR_NONE.get(name)
    if columns is None:
        return
    rows = rows_of(body, columns)
    if not rows:
        if not says_none(body) or tables(body):
            yield f"has no table with the columns {', '.join(columns)}", "SPL-059"
        return
    for n, cells in enumerate(rows, 1):
        if not all(cells):
            yield f"row {n}: empty cell", "SPL-059"
        elif name == "Risks" and cells[1] not in LEVELS:
            yield f"row {n}: unknown level '{cells[1]}'", "SPL-059"


def check_sections(v, errors):
    for file, names in REQUIRED_SECTIONS.items():
        if not (v["dir"] / file).is_file():
            continue  # reported as a missing file
        found = [(unnumbered(h), body) for h, _, body in level2_sections(read(v["dir"] / file))]
        for name in names:
            bodies = [body for heading, body in found if heading == name]
            problems = [("is missing", "SPL-058")] if not bodies else \
                list(section_problems(name, bodies[0]))
            if len(bodies) > 1:
                problems.append(("is there twice", "SPL-058"))
            errors.extend(
                f"{v['where']}/{file}: section '{name}' {c}; fix: write the section, or say in "
                f"one sentence why it does not apply ({rule})" for c, rule in problems)


def covered(cell, defined):
    """(IDs that a cell of the column Requirements names, problems)."""
    ids, problems = [], []
    for part in (p.strip() for p in cell.split(",")):
        m = RANGE.fullmatch(part)
        if not m:
            problems.append(f"bad range '{part}'")
        elif m.group(2):
            within = ids_of_range(m.group(1), m.group(2), defined)
            if within is None:
                problems.append(f"bad range '{part}'")
            ids += within or []
        else:
            ids.append(m.group(1))
    return ids, problems


def proofs(vdir):
    """{ID: [proof]} of the table Verification, or None without the table."""
    body = section_body(read(vdir / "journeys.md"), "Verification")
    table = body and find_table(body, VERIFICATION)
    if not table:
        return None
    defined, found = requirement_blocks(read(vdir / "requirements.md")), {}
    for _, cells in table[2]:
        for rid in covered(cells[0], defined)[0]:
            found.setdefault(rid, []).append(cells[2])
    return found


def verification_problems(body, defined):
    table = find_table(body, VERIFICATION)
    if table is None:
        yield f"no table with the columns {', '.join(VERIFICATION)}"
        return
    proven = []
    for n, (_, cells) in enumerate(table[2], 1):
        if not all(cells):
            yield f"row {n}: empty cell"
            continue
        ids, problems = covered(cells[0], defined)
        yield from (f"row {n}: {p}" for p in problems)
        for method in (m.strip() for m in cells[1].split(",")):
            if method not in METHODS:
                yield f"row {n}: unknown method '{method}'"
        yield from (f"{rid} is not defined in requirements.md" for rid in ids
                    if rid not in defined)
        proven += ids
    yield from (f"{rid} has no proof" for rid in defined if rid not in proven)


def check_verification(v, errors):
    journeys, requirements = v["dir"] / "journeys.md", v["dir"] / "requirements.md"
    if not journeys.is_file() or not requirements.is_file():
        return
    body = section_body(read(journeys), "Verification")
    if not body or not body.strip():
        return  # reported by check_sections
    errors.extend(
        f"{v['where']}/journeys.md: {cause}; fix: name a method and a proof for each "
        "requirement (SPL-060)"
        for cause in verification_problems(body, requirement_blocks(read(requirements))))


def text_problems(vdir, where, files=(SUMMARY, *REQUIRED_SECTIONS)):
    """A finding for each file that exists and is not UTF-8 text."""
    found = []
    for file in files:
        try:
            if (vdir / file).is_file():
                read(vdir / file)
        except (OSError, UnicodeDecodeError) as e:
            found.append(f"{where}/{file}: cannot read ({e}); fix: save it as UTF-8")
    return found


def check_readable(v, book, errors, warnings):
    """Everything a person needs to read and approve a new version."""
    unreadable = text_problems(v["dir"], v["where"])
    errors.extend(unreadable)
    check_answers(v, book, errors)
    if not unreadable:
        check_summary(v, book, errors, warnings)
        check_sections(v, errors)
        check_verification(v, errors)
    check_values(v, book, errors)
    check_views(v, book, errors)
