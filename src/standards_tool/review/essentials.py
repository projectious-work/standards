# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""How each part of the rulebook is shown."""
import re

from ..foundation import split_code, strip_fences
from ..specs import (
    APPROVE, KNOWN_PARTS, LEVELS, OPEN_POINTS, PART_COLUMNS, PART_KINDS, RISKS, answers_of,
    level3_sections, options_in,
)
from .blocks import text_blocks
from .look import fold, views_html
from .operated import (
    board_html, prototype_entry, prototype_html, switches_html, tasks_in, values_html,
)
from .writer import ONE_IMAGE, ONLY_IMAGES, escaped, html_table

LEVEL_SIGNS = {"high": "\u25b2", "medium": "\u25c6", "low": "\u25cf"}
LEVEL_CSS = {"high": "bad", "medium": "warn", "low": "plain"}
STATE_CSS = {"done": "good", "in progress": "new", "stopped": "bad"}
MAIN_RISKS = 5
MAIN_PARTS = tuple(p for p, (area, _) in KNOWN_PARTS.items() if area == "essentials")
EARLIER = "<p>{} was frozen before this part was required.</p>"


def earlier(v):
    return EARLIER.format(escaped(v["ref"]))


def without_images(text):
    return "\n\n".join(part for part in re.split(r"\n\s*\n", text)
                       if not ONLY_IMAGES.fullmatch(part))


def section_place(v, names):
    """The place of the first section of the summary with one of these names."""
    sections = v["summary"]["sections"] if v["summary"] else ()
    return next((i for i, s in enumerate(sections) if s[0] in names), None)


def part_place(v, part, book):
    """The place of the section that a part shows."""
    return section_place(v, {book["blocks"][part]["name"]}
                         | ({APPROVE} if part == "decide" else set()))


def shown_body(v, part, book):
    """The text of a part as shown: the translation, else the original."""
    place = part_place(v, part, book)
    if place is None:
        return None
    body = (v["translation"] or v["summary"])["sections"][place][1]
    return body if answers_of(v["meta"]) else without_images(body)   # look shows them


def blocks_with(page, v, body, part, make):
    """The blocks of a text; make(rows, columns) draws the table of the part. In a
    translation it is the first table with as many columns."""
    writer, columns, out, waiting = page.writer(v), list(PART_COLUMNS[part]), [], True
    for block in text_blocks(body):
        if waiting and block[0] == "table" and (
                block[1] == columns or v["translation"] and len(block[1]) == len(columns)):
            waiting = False
            rows = [[writer.inline(c) for c in cells] for cells in block[2]]
            out.append(make(rows, [writer.inline(c) for c in block[1]]))
        else:
            out.append(writer.blocks([block], 2))
    return "".join(out)


def table_as(css):
    return lambda rows, columns: html_table(columns, [(None, "", rows)], css)


def figure_cards(rows, _):
    cells = "".join(f"<li><b>{figure}</b><span>{words}</span></li>" for figure, words in rows)
    return f'<ul class="figures">{cells}</ul>'


def decision_list(rows, _):
    return '<ol class="decisions">' + "".join(
        f"<li><div><b>{point}</b><div>{words}</div></div></li>" for point, words in rows) + "</ol>"


def time_line(rows, _):
    return '<ol class="time">' + "".join(
        f'<li><span class="when">{when}</span><div><b>{step}</b><p>{result}</p></div></li>'
        for step, result, when in rows) + "</ol>"


def state_table(rows, columns):
    rows = [[step, f'<span class="badge {STATE_CSS.get(state, "plain")}">{state}</span>', rest]
            for step, state, rest in rows]
    return html_table(columns, [(None, "", rows)], "states")


TABLES = {"changes": table_as("compare"), "decide": decision_list, "figures": figure_cards,
          "milestones": time_line, "status": state_table, "incident": table_as("pair"),
          "data": table_as("free"), "tests": table_as("pair"),
          "migration": table_as("pair"), "costs": table_as("costs")}


def translated_options(v, body, book):
    """The options of a translation: its texts, and what each is from the original
    by position. None when they do not have the same lists, or when the points for
    or against have several names, of which only one would be shown."""
    source = v["summary"]["sections"][part_place(v, "options", book)][1]
    shown, options = options_in(body), options_in(source)
    if [len(o["items"]) for o in shown] != [len(o["items"]) for o in options]:
        return None
    found = [{**o, "recommended": old["recommended"], "sorts": [k for k, _ in old["items"]]}
             for o, old in zip(shown, options)]
    for o in found:
        named = {(sort, k) for sort, (k, _) in zip(o["sorts"], o["items"])}
        if any(sum(sort == s for s, _ in named) > 1 for sort in ("For", "Against")):
            return None
    return found


def options_html(page, v, body):
    """The options side by side."""
    writer, cards = page.writer(v), []
    options = translated_options(v, body, page.book) if v["translation"] else options_in(body)
    if options is None:
        return writer.markdown(body, 2)
    intro = level3_sections(body)[0]
    for o in options:
        sorts = o.get("sorts") or [k for k, _ in o["items"]]
        items = list(zip(sorts, o["items"]))

        def points(sort, css, items=items):
            own = [item for k, item in items if k == sort]
            title = writer.inline(own[0][0]) if own else sort
            texts = "".join(f"<li>{writer.inline(t)}</li>" for _, t in own)
            return f'<div class="{css}"><b>{title}</b><ul>{texts}</ul></div>'
        chosen = '<span class="badge new" lang="en">Recommended</span>' \
            if o["recommended"] else ""
        criteria = "".join(f"<div><dt>{writer.inline(k)}</dt><dd>{writer.inline(t)}</dd></div>"
                           for sort, (k, t) in items if sort not in ("For", "Against"))
        cards.append(
            f'<div class="option{" chosen" if chosen else ""}"><div>{chosen}'
            f'<{page.sub}>{writer.inline(o["name"])}</{page.sub}></div>'
            f'<div>{writer.markdown(o["body"], 3)}</div>'
            f'{points("For", "for")}{points("Against", "against")}'
            f'<dl>{criteria}</dl></div>')
    return f'{writer.markdown(intro, 2)}<div class="options">{"".join(cards)}</div>'


def look_html(page, v, body):
    """The part look; for an earlier version the images of its summary."""
    if body is None:
        prose, _ = split_code(strip_fences(v["summary"]["text"] if v["summary"] else ""))
        return "".join(page.figure(v, path, alt) or f"<p>{escaped(alt)}</p>"
                       for alt, path in ONE_IMAGE.findall(prose)) or earlier(v)
    return page.writer(v).markdown(body, 2)


def views_of(v, kind):
    return [(n, e) for n, e in enumerate(v["views"], 1) if e.get("kind") == kind]


def text_before(page, v, part, body):
    """The text of an operated part outside its switches or its table."""
    if part == "flags":
        text = page.writer(v).markdown(level3_sections(body)[0], 2)
    else:
        blocks, rows = text_blocks(body), tasks_in(page, v, body)
        board = next((b for b in blocks if b[0] == "table" and list(b[2]) == rows), None)
        blocks = [b for b in blocks if b is not board]
        text = page.writer(v).blocks(blocks, 2)
    return f"<div{page.lang(v, True)}>{text}</div>" if text else ""


def part_html(page, v, part):
    """One part for one version."""
    body, lang = shown_body(v, part, page.book), page.lang(v, True)
    note = page.translation_note(v) if body is not None else ""
    if part == "look":
        return f"{note}<div{lang}>{look_html(page, v, body)}</div>"
    if part == "prototype":
        return prototype_html(page, v) if prototype_entry(v) else earlier(v)
    if part == "tuner":
        return values_html(page, v) if v["tuned"] else earlier(v)
    if part in ("flags", "priority") and body is not None:
        make = switches_html if part == "flags" else board_html
        return note + text_before(page, v, part, body) + make(page, v, body)
    out = []
    if part in PART_KINDS:
        entries = views_of(v, PART_KINDS[part])
        out += [f"<p{page.lang(v)}>{page.writer(v).inline(str(e['none']))}</p>"
                for _, e in entries if "none" in e]
        out.append(views_html(page, v, [(n, e) for n, e in entries if "none" not in e],
                              page.sub))
    if body is None:
        return "".join(out) if part in PART_KINDS else earlier(v)
    if part == "options":
        text = options_html(page, v, body)
    elif part in TABLES:
        text = blocks_with(page, v, body, part, TABLES[part])
    else:
        text = page.writer(v).markdown(body, 2)
    return f"{''.join(out)}{note}<div{lang}>{text}</div>"


# Risks and open points: one table over all versions

def said(page, v, text):
    return f"<span{page.lang(v)}>{text}</span>"


def texts_instead(page, key):
    """What stands in place of a table: the text of a None, or a notice."""
    out = []
    for v in page.versions:
        if v[key] is None:
            out.append(earlier(v))
        elif isinstance(v[key], str):
            head = f"<h3>{page.name(v)}</h3>" if page.several else ""
            out.append(f"{head}<div{page.lang(v)}>{page.writer(v).markdown(v[key], 3)}</div>")
    return "".join(out)


def risks_html(page):
    rows = []
    for v in page.versions:
        writer = page.writer(v)
        for risk, level, response in v["risks"] if isinstance(v["risks"], list) else ():
            sign = f"{LEVEL_SIGNS[level]} " if level in LEVELS else ""
            row = [said(page, v, writer.inline(risk)),
                   f'<span class="badge {LEVEL_CSS.get(level, "plain")}">{sign}'
                   f"{escaped(level)}</span>", said(page, v, writer.inline(response))]
            rows.append((LEVELS.index(level) if level in LEVELS else len(LEVELS), level,
                         [*row, page.name(v)] if page.several else row))
    rows.sort(key=lambda r: r[0])
    columns = [*RISKS, "Contract"] if page.several else list(RISKS)
    counts = ", ".join(f"{sum(r[1] == k for r in rows)} {k}" for k in LEVELS)
    out = [f'<p class="intro">Risks: {counts}.</p>']
    if rows:
        out.append(html_table(columns, [(None, "", [r[2] for r in rows[:MAIN_RISKS]])], "risks"))
    if len(rows) > MAIN_RISKS:
        out.append(fold(f"All {len(rows)} risks", "", html_table(
            columns, [(None, "", [r[2] for r in rows])], "risks")))
    return "".join(out) + texts_instead(page, "risks")


def open_html(page):
    groups, total = [], 0
    for v in page.versions:
        points, writer = v["open_points"], page.writer(v)
        if isinstance(points, list) and points:
            total += len(points)
            groups.append((page.name(v) if page.several else None, "", [
                [said(page, v, writer.inline(c)) for c in cells] for cells in points]))
    count = f"{total} open point{'' if total == 1 else 's'}."
    table = html_table(list(OPEN_POINTS), groups, "open") if groups else ""
    return f'<p class="intro">{count}</p>{table}{texts_instead(page, "open_points")}'

