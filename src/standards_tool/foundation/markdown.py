# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Markdown: fences, code spans, sections, and heading anchors."""
import re

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`)((?:(?!\n[ \t]*\n).)+?)(?<!`)\1(?!`)", re.S)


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


def split_code(text):
    """Return (prose with code spans blanked, [(line, span content)])."""
    spans = [(text.count("\n", 0, m.start()) + 1,
              " ".join(m.group(2).split()))
             for m in CODE_SPAN.finditer(text)]
    prose = CODE_SPAN.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)
    return prose, spans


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
