# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The Markdown subset of the page: which blocks a text consists of."""
import re

from ..foundation import heading_of, table_at

BLOCK_FENCE = re.compile(r"( {0,3})(`{3,}|~{3,})(.*)")
BLOCK_QUOTE = re.compile(r" {0,3}> ?(.*)")
BLOCK_ITEM = re.compile(r"( {0,3})([-*+]|[0-9]{1,9}[.)])([ \t]+)(\S.*)")
MAX_DEPTH = 20   # deeper lists and quotes stay plain text


def text_blocks(text, depth=0):
    """The blocks of a text, each a tuple that starts with its sort:
    ("heading", level, text), ("text", text), ("table", columns, rows),
    ("code", text, words behind the opening fence), ("quote", blocks), ("list", first number or None, items);
    an item is a list of blocks. What the subset does not know is text."""
    lines, blocks, i = text.expandtabs(4).splitlines(), [], 0
    while i < len(lines):
        if not lines[i].strip():
            i += 1
            continue
        block, i = next_block(lines, i, depth)
        blocks.append(block)
    return blocks


def next_block(lines, i, depth):
    line = lines[i]
    if fence := BLOCK_FENCE.fullmatch(line):
        return code_block(lines, i, fence)
    if heading := heading_of(line):
        return ("heading", *heading), i + 1
    if table := table_at(lines, i):
        return ("table", table[0], table[1]), table[2]
    if depth < MAX_DEPTH and BLOCK_QUOTE.fullmatch(line):
        inner = []
        while i < len(lines) and (m := BLOCK_QUOTE.fullmatch(lines[i])):
            inner.append(m.group(1))
            i += 1
        return ("quote", text_blocks("\n".join(inner), depth + 1)), i
    if depth < MAX_DEPTH and BLOCK_ITEM.fullmatch(line):
        return list_block(lines, i, depth)
    start = i
    i += 1
    while i < len(lines) and lines[i].strip() and not starts_block(lines, i):
        i += 1
    return ("text", "\n".join(part.strip() for part in lines[start:i])), i


def starts_block(lines, i):
    """Whether line i ends the paragraph before it."""
    item = BLOCK_ITEM.fullmatch(lines[i])
    return bool(BLOCK_FENCE.fullmatch(lines[i]) or heading_of(lines[i])
                or BLOCK_QUOTE.fullmatch(lines[i]) or table_at(lines, i)
                or item and item.group(2)[:-1] in ("", "1"))


def code_block(lines, i, fence):
    indent, mark, inner = len(fence.group(1)), fence.group(2), []
    i += 1
    while i < len(lines):
        end = lines[i].strip()
        if len(end) >= len(mark) and not end.strip(mark[0]):
            i += 1
            break
        line = lines[i]
        inner.append(line[min(indent, len(line) - len(line.lstrip())):])
        i += 1
    return ("code", "\n".join(inner), fence.group(3).strip()), i


def list_block(lines, i, depth):
    first = BLOCK_ITEM.fullmatch(lines[i])
    sort, items = first.group(2)[-1], []
    while i < len(lines) and (m := BLOCK_ITEM.fullmatch(lines[i])) and \
            m.group(2)[-1] == sort:
        space = m.group(3) if len(m.group(3)) < 5 else " "
        width = len(m.group(1) + m.group(2) + space)
        part = [lines[i][width:]]
        i += 1
        while i < len(lines):
            line = lines[i]
            if not line.strip():
                end = i
                while end < len(lines) and not lines[end].strip():
                    end += 1
                if end == len(lines) or not lines[end].startswith(" " * width):
                    break
                part += [""] * (end - i)
                i = end
                continue
            if line.startswith(" " * width):
                part.append(line[width:])
            elif part[-1].strip() and not starts_block(lines, i) and \
                    not BLOCK_ITEM.fullmatch(line):
                part.append(line)   # the paragraph goes on without its indent
            else:
                break
            i += 1
        items.append(text_blocks("\n".join(part), depth + 1))
        while i < len(lines) and not lines[i].strip():
            i += 1
    number = first.group(2)[:-1]
    return ("list", int(number) if number else None, items), i
