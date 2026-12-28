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
    """(title, text before the first section, [(heading, text with its subsections)]); no line
    of a fenced block is a heading."""
    title, opening, sections, fence = "", [], [], ""
    for line in text.splitlines():
        mark = line.strip()[:3]
        if mark in ("```", "~~~") and fence in ("", mark):
            fence = "" if fence else mark
        heading = None if fence else HEADING.match(line)
        if heading and not title and not sections and not "".join(opening).strip():
            title = heading.group(2)
        elif heading:
            level = len(heading.group(1))
            for one in sections:
                one["open"] = one["open"] and one["level"] < level
            sections.append({"level": level, "name": heading.group(2), "open": True, "text": []})
        elif not title and not sections and TITLE.search(line):
            title = line.strip("*_ ")  # a title in bold or as plain text
        elif not sections:
            opening.append(line)
        else:
            for one in sections:
                if one["open"]:
                    one["text"].append(line)
    return title, "\n".join(opening), [(s["name"], "\n".join(s["text"])) for s in sections]


def sentences(text):
    """Number of sentences; code, links, and version numbers hold no end of one."""
    text = re.sub(r"`[^`]*`", "code", text)
    text = re.sub(r"\]\([^)]*\)", "]", text)
    text = re.sub(r"(?<=\d)\.(?=\d)", "", text)
    text = re.sub(r"\b(?:e\.g|i\.e|etc)\.", "", text)
    return len(re.findall(r"[^\s.!?*_)\]][*_)\]\"']*[.!?]+[*_)\"']*(?=\s|$)", text))


def is_command(text):
    """A command in a block of code or between backticks."""
    blocks = re.findall(r"(?ms)^\s*(```|~~~)[^\n]*\n(.*?)^\s*\1", text)
    code = [body for _, body in blocks] + re.findall(r"`([^`]+)`", text) + \
        re.findall(r"(?m)^(?: {4}|\t)(.*)$", text)
    return any(re.search(r"(?:pipx|pip|uv)\s.*tidelist", c) for c in code)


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
            for h, t in sections),
    }))


main(Path(sys.argv[1]))
