# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Markdown: fences, code spans, sections, tables, and heading anchors."""
import re

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
WIDE_TABLE = 10   # columns; short rows of a wider table are not filled up
TABLE_CELL_RULE = re.compile(r":?-+:?")  # use fullmatch
CELL_END = re.compile(r"(?<!\\)\|")


def strip_fences(text, unclosed=None):
    """Blank fenced code blocks, keeping line numbers. If a fence is never
    closed, append its 1-based start line to the list `unclosed`."""
    out, fence, start = [], None, 0
    for n, line in enumerate(text.splitlines(keepends=True), 1):
        m = FENCE.match(line)
        if fence is None and m:
            fence, start = m.group(1), n
            out.append("\n")
        elif fence is not None:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) \
                    and not line.strip().lstrip(fence[0]):
                fence = None
            out.append("\n")
        else:
            out.append(line)
    if fence is not None and unclosed is not None:
        unclosed.append(start)
    return "".join(out)


def fence_count(text):
    """The number of fenced code blocks."""
    count, fence = 0, None
    for line in text.splitlines():
        m = FENCE.match(line)
        if fence is None and m:
            count, fence = count + 1, m.group(1)
        elif m and m.group(1).startswith(fence) and not line.strip().lstrip(fence[0]):
            fence = None
    return count


def code_spans(text):
    """[(start, end, content)] of the code spans: a run of backticks and the next
    run of the same length in the paragraph. Linear, also for many runs."""
    spans, start = [], 0
    for gap in [*re.finditer(r"\n(?=[ \t]*\n)", text), None]:
        end = gap.start() if gap else len(text)
        runs = [m.span() for m in re.compile("`+").finditer(text, start, end)]
        later, closers = {}, {}
        for run in reversed(runs):
            closers[run] = later.get(run[1] - run[0])
            later[run[1] - run[0]] = run
        done = start
        for run in runs:
            closer = closers[run]
            if run[0] >= done and closer:
                spans.append((run[0], closer[1], text[run[1]:closer[0]]))
                done = closer[1]
        start = end
    return spans


def split_code(text):
    """Return (prose with code spans blanked, [(line, span content)])."""
    spans, prose, last, line = [], [], 0, 1
    for start, end, content in code_spans(text):
        line += text.count("\n", last, start)
        spans.append((line, " ".join(content.split())))
        line += text.count("\n", start, end)
        prose += [text[last:start], re.sub(r"[^\n]", " ", text[start:end])]
        last = end
    return "".join([*prose, text[last:]]), spans


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def section_ranges(text):
    """{heading: (first line, last line)} for every '## ' section."""
    heads = [(line_of(text, m.start()), m.group(1).strip())
             for m in re.finditer(r"^## (.+)$", text, re.M)]
    total = text.count("\n") + 1
    return {h: (start, heads[i + 1][0] - 1 if i + 1 < len(heads) else total)
            for i, (start, h) in enumerate(heads)}


def section_lines(text, heading):
    r = section_ranges(text).get(heading)
    if not r:
        return []
    lines = text.splitlines()
    return [(n, lines[n - 1]) for n in range(r[0] + 1, min(r[1], len(lines)) + 1)]


def github_slug(heading):
    """GitHub heading anchor: rendered text, lowercased, punctuation dropped."""
    s = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    s = re.sub(r"<[^>]+>", "", s).strip().lower()
    return re.sub(r"[^\w\- ]", "", s).replace(" ", "-")


def anchors(text):
    seen, out = {}, set()
    for h in re.findall(r"^#{1,6} +(.+?) *#*$", strip_fences(text), re.M):
        slug = github_slug(h)
        n = seen.get(slug, 0)
        seen[slug] = n + 1
        out.add(slug if n == 0 else f"{slug}-{n}")
    out |= set(re.findall(r"""<a\s+(?:id|name)=["']([^"']+)["']""", text))
    return out


def heading_of(line):
    """(level, text) of a line that is a heading with '#', else None."""
    m = re.fullmatch(r" {0,3}(#{1,6})(?:[ \t](.*))?", line)
    if not m:
        return None
    text = (m.group(2) or "").strip()
    bare = text.rstrip("#")
    return len(m.group(1)), bare.strip() if not bare or bare[-1] in " \t" else text


def level2_sections(text):
    """[(heading, line number, body)] of the level-2 sections."""
    lines, plain = text.splitlines(), strip_fences(text).splitlines()
    heads = [(i, h[1]) for i, line in enumerate(plain)
             if (h := heading_of(line)) and h[0] == 2]
    ends = [i for i, _ in heads[1:]] + [len(lines)]
    return [(name, i + 1, "\n".join(lines[i + 1:end]))
            for (i, name), end in zip(heads, ends)]


def split_row(line, count=None):
    """The cells of a table row. What follows the last of `count` columns
    stays in that cell, so that no text is lost."""
    line = line.strip()
    line = line[1:] if line.startswith("|") else line
    cells = CELL_END.split(line)
    if len(cells) > 1 and not cells[-1].strip():
        cells.pop()
    if count and len(cells) > count:
        cells[count - 1:] = ["|".join(cells[count - 1:])]
    return [c.strip().replace("\\|", "|") for c in cells]


def table_at(lines, i):
    """(columns, [cells], index after it) of the table that starts at line i,
    or None. A row that is too short gets empty cells, except in a wide table."""
    if i + 1 >= len(lines) or "|" not in lines[i] or "-" not in lines[i + 1]:
        return None
    columns, rows, end = split_row(lines[i]), [], i + 2
    rule = split_row(lines[i + 1])
    if len(rule) != len(columns) or \
            not all(TABLE_CELL_RULE.fullmatch(c) for c in rule):
        return None
    while end < len(lines) and "|" in lines[end]:
        cells = split_row(lines[end], len(columns))
        missing = len(columns) - len(cells) if len(columns) <= WIDE_TABLE else 0
        rows.append(cells + [""] * missing)
        end += 1
    return columns, rows, end


def tables(text):
    """[(line index of the header, columns, [(line index, cells)])]."""
    lines, found, i = strip_fences(text).splitlines(), [], 0
    while i < len(lines):
        table = table_at(lines, i)
        if table:
            found.append((i, table[0], list(enumerate(table[1], i + 2))))
        i = table[2] if table else i + 1
    return found


def find_table(text, columns):
    """The first table with exactly these columns, or None."""
    return next((t for t in tables(text) if t[1] == list(columns)), None)


def rows_of(text, columns):
    """The rows of all tables with exactly these columns, or None without one."""
    found = [t for t in tables(text) if t[1] == list(columns)]
    return [cells for t in found for _, cells in t[2]] if found else None
