# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""What a section of summary.md consists of: title, images, headings, and lists."""
import re

from ..foundation import heading_of, split_code, strip_fences

NAMED_ITEM = re.compile(r"[-*+] +([^:]+): +(\S.*)")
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


def listed_items(text):
    """(the other lines, [[name, value]] of the list, whether an item has no name)
    of a text with one list of `<name>: <value>`."""
    items, words, loose = [], [], False
    for line in text.splitlines():
        m = NAMED_ITEM.fullmatch(line)
        if m:
            items.append([m.group(1).strip(), m.group(2)])
        elif re.match(r"[-*+] ", line):
            loose = True
            items.append(["", line[2:].strip()])
        elif items and line.strip():
            items[-1][1] += " " + line.strip()
        else:
            words.append(line)
    return words, items, loose


def listed_problems(images, listed, alternatives=False):
    for path in images:
        if path not in listed:
            yield f"{path} is not the file of a listed view"
        elif listed[path].get("alternative") is True and not alternatives:
            yield f"{path} is an alternative"
