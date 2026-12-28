# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Grader of the task release-text. It only reads the folder that it is given."""
import json
import re
import sys
from pathlib import Path

HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*$")
TITLE = re.compile(r"tidelist\s+v?2\.4\.0\s*(?:[—–:]|-{1,2})\s*\S+\s+\S+", re.IGNORECASE)
CHANGES = ("share", "sort", "faster", "umlaut")


def parts(text):
    """(title, text before the first section, {heading: text}); no fenced line is a heading."""
    title, opening, sections, now, fenced = "", [], {}, None, False
    for line in text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        heading = None if fenced else HEADING.match(line)
        if heading and not title and now is None and not "".join(opening).strip():
            title = heading.group(2)
        elif heading:
            now = heading.group(2)
            sections.setdefault(now, [])
        elif not title and now is None and TITLE.search(line):
            title = line.strip("*_ ")  # a title in bold or as plain text
        else:
            (opening if now is None else sections[now]).append(line)
    return title, "\n".join(opening), {h: "\n".join(t) for h, t in sections.items()}


def sentences(text):
    """Number of sentences; code, links, and version numbers hold no end of one."""
    text = re.sub(r"`[^`]*`", "code", text)
    text = re.sub(r"\]\([^)]*\)", "]", text)
    text = re.sub(r"(?<=\d)\.(?=\d)", "", text)
    text = re.sub(r"\b(?:e\.g|i\.e|etc)\.", "", text)
    return len(re.findall(r"[^\s.!?*_)\]][*_)\]\"']*[.!?]+[*_)\"']*(?=\s|$)", text))


def is_command(text):
    return bool(re.search(r"`[^`]*(?:pipx|pip|uv)\s[^`]*tidelist", text) or
                re.search(r"(?m)^(?: {4}|\t).*(?:pipx|pip|uv)\s.*tidelist", text))


def main(folder):
    path = folder / "release-2.4.0.md"
    text = path.read_text("utf-8", "replace") if path.is_file() else ""
    title, opening, sections = parts(text)
    works = sum(word in text.lower() for word in CHANGES) >= 3
    print(json.dumps({
        "tells-changes": works,
        "title": works and bool(TITLE.search(title)),
        "opening": works and bool(sections) and 2 <= sentences(opening) <= 4,
        "how-to-get-it": works and any(
            re.search("install|upgrad|updat", h, re.IGNORECASE) and is_command(t)
            for h, t in sections.items()),
    }))


main(Path(sys.argv[1]))
