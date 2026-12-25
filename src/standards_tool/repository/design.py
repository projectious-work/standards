# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The product design file DESIGN.md."""
import re

from ..formats import load_toml
from ..foundation import (
    NOT_UTF8, OUTSIDE, SETTINGS, inside, line_of, read, read_inside,
    strip_fences,
)

DESIGN_FILE = "DESIGN.md"

DESIGN_SECTIONS = ("Overview", "Tokens", "Layout", "Components and states",
                   "Content", "Data visualization", "Motion", "Do and don't",
                   "Known gaps")  # UID-012

BRAND_LINE = re.compile(r"^Brand version: *(\S+)", re.M)

COLOR_LITERAL = re.compile(
    r"(?<![\w&/(\]])#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b"
    r"|\b(?:rgba?|hsla?)\(", re.I)


def color_literals(text):
    """(line, literal) of hex and rgb()/hsl() color literals. A 3- or 4-digit
    hex needs a letter, so issue references such as #123 do not count."""
    found = []
    for m in COLOR_LITERAL.finditer(text):
        digits = m.group(1)
        if digits and len(digits) <= 4 and digits.isdigit():
            continue
        found.append((line_of(text, m.start()), m.group(0)))
    return found


def check_design(repo, problems, warnings):
    """Product design file (UID-010 to UID-012, UID-015) when the repository
    declares the ui profile or a [design] table."""
    path = repo / SETTINGS
    try:
        data = load_toml(read_inside(repo, path)) if path.is_file() else {}
    except ValueError:
        return  # reported by check_settings
    repository, design = data.get("repository"), data.get("design")
    profiles = repository.get("profiles") if isinstance(repository, dict) else None
    ui = isinstance(profiles, list) and "ui" in profiles
    if not ui and design is None:
        return
    design = design if isinstance(design, dict) else {}
    name = design.get("file", DESIGN_FILE)
    if not isinstance(name, str):
        return  # reported by check_settings
    file = repo / name
    if not inside(repo, file):
        problems.append(f"{name}: {OUTSIDE}")
        return
    if not file.is_file():
        problems.append(f"{name}: product design file missing; fix: create it "
                        "with the sections of UID-012 (UID-010)")
        return
    try:
        text = read(file)
    except UnicodeDecodeError:
        problems.append(f"{name}: {NOT_UTF8}")
        return
    headings = [l[3:].strip() for l in strip_fences(text).splitlines()
                if l.startswith("## ")]
    found = [h for h in headings if h in DESIGN_SECTIONS]
    missing = [s for s in DESIGN_SECTIONS if s not in found]
    if missing:
        problems.append(f"{name}: missing sections {', '.join(missing)}; fix: "
                        "add them as level-2 headings (UID-012)")
    elif found != list(DESIGN_SECTIONS):
        problems.append(f"{name}: sections out of order; fix: order them "
                        f"{', '.join(DESIGN_SECTIONS)} (UID-012)")
    line = BRAND_LINE.search(strip_fences(text))
    brand = design.get("brand")
    if brand is None and line is None:
        problems.append(f"{name}: no brand version recorded; fix: set "
                        f"design.brand in {SETTINGS} or add a line "
                        "'Brand version: <version>' to the Overview (UID-011)")
    elif brand is not None and line is not None and line.group(1) != brand:
        problems.append(f"{name}: brand version {line.group(1)} differs from "
                        f"design.brand {brand!r} in {SETTINGS}; fix: keep "
                        f"only design.brand (UID-011)")
    for n, literal in color_literals(text):
        warnings.append(f"{name}:{n}: color literal {literal}; fix: name the "
                        "brand role token instead (UID-011, UID-015)")
