# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Translations of a summary: read one and compare it with the original."""
from itertools import zip_longest

from ..foundation import level2_sections, tables
from ..specs import CITED, PROMISES, board_place, images_in, summary_title, switches_in


def translated_summary(text, version, book):
    """The translation as {title, text, sections}; ValueError with the cause
    when it does not have the same parts as the summary of the version."""
    original = version["summary"]
    if original is None:
        raise ValueError("version has no summary")
    title = summary_title(text)
    if title is None:
        raise ValueError("no title")
    sections = [(name, body) for name, _, body in level2_sections(text)]
    wanted = len(original["sections"])
    if len(sections) != wanted:
        raise ValueError(f"{len(sections)} sections instead of {wanted}")
    if not all(body.strip() for _, body in sections):
        raise ValueError("an empty section")
    if images_in(text) != images_in(original["text"]):
        raise ValueError("other images than the original")
    pairs = zip_longest(sections, original["sections"], fillvalue=("", ""))
    for k, ((_, body), (name, source)) in enumerate(pairs, 1):
        compare_tables(k, body, source, name == PROMISES)
        place = board_place(book, original["sections"])
        if fixed_words(book, name, body, place) != fixed_words(book, name, source, place):
            raise ValueError("another key, start value, label of an item, or column of the "
                             f"board than the original in section {k}")
    return {"title": title, "text": text, "sections": sections}


def fixed_words(book, name, body, place):
    """What a translation keeps of a part that the reader operates. place: of the board."""
    names = {part: book["blocks"][part]["name"] for part in ("flags", "priority")
             if part in book["blocks"]}
    if name == names.get("flags"):
        return [([k for k, _ in s["items"]], s["key"], dict(map(tuple, s["items"])).get("Starts"))
                for s in switches_in(body)]
    if name == names.get("priority"):
        return [cells[-1] for table in tables(body)[place:][:1] for _, cells in table[2]]
    return None


def compare_tables(k, body, source, promises):
    """The tables of section k have the same size and, in the promises, the
    same citations."""
    nothing = (0, [], [])
    for new, old in zip_longest(tables(body), tables(source), fillvalue=nothing):
        for count, wanted, what in ((len(new[2]), len(old[2]), "rows"),
                                    (len(new[1]), len(old[1]), "columns")):
            if count != wanted:
                raise ValueError(f"{count} {what} instead of {wanted} in section {k}")
        if not all(cell for _, cells in new[2] for cell in cells):
            raise ValueError(f"an empty cell in section {k}")
        if not promises:
            continue
        for n, ((_, cells), (_, others)) in enumerate(zip(new[2], old[2]), 1):
            if CITED.findall(" ".join(cells)) != CITED.findall(" ".join(others)):
                raise ValueError(f"other citations in promise {n}")
