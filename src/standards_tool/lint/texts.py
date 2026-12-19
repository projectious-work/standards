# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Required parts of a standard: briefing, purpose, anchor line."""
import re

from ..bundle import briefing_section, rel, standard_files
from ..foundation import read, split_code, strip_fences

BRIEFING_LINES = 6


def lint_briefings(bundle, problems, long_briefing=()):
    for path in standard_files(bundle):
        name = rel(bundle, path)
        if name == "README.md":
            continue
        body = briefing_section(strip_fences(read(path)))
        if body is None:
            problems.append(f"{name}: no '## Agent briefing' section; fix: add "
                            f"one with at most {BRIEFING_LINES} lines")
            continue
        lines = [l for l in body.splitlines() if l.strip().lstrip(">").strip()]
        if len(lines) > BRIEFING_LINES and name not in long_briefing:
            problems.append(f"{name}: agent briefing has {len(lines)} lines; "
                            f"fix: shorten it to at most {BRIEFING_LINES}")


def lint_purpose(bundle, problems):
    """lint.purpose-section (SAU-058)."""
    for path in standard_files(bundle):
        name = rel(bundle, path)
        if name != "README.md" and not re.search(
                r"^## Purpose and scope[ \t]*$", strip_fences(read(path)), re.M):
            problems.append(f"{name}: no '## Purpose and scope' section; fix: "
                            "add it")


ITALIC = re.compile(r"(?<![*\w])\*(?![\s*])[^*\n]+?(?<![\s*])\*(?![*\w])")


def lint_anchor_line(bundle, problems, m):
    """lint.anchor-line (SAU-059): italic terms need the Semantic Anchors line."""
    link = f"[Semantic Anchors]({m.catalog})"
    for path in standard_files(bundle):
        name = rel(bundle, path)
        if name == "README.md":
            continue
        text = read(path)
        prose, _ = split_code(strip_fences(text))
        if ITALIC.search(prose) and not any(link in l for l in text.splitlines()):
            problems.append(f"{name}: uses italic terms but has no Semantic "
                            f"Anchors line; fix: add a line linking {link}")
