# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The parts a person reads to decide: summary, risks, findings, and prose."""
import re

from ..foundation import tables
from ..specs import (
    LEVELS, OPEN_POINTS, RISKS, SUMMARY_COLUMNS, SUMMARY_SECTIONS, image_path, images_in,
)
from .blocks import text_blocks
from .writer import escaped, html_table

LEVEL_SIGNS = {"high": "\u25b2", "medium": "\u25c6", "low": "\u25cf"}
TABLE_STYLES = {"What changes": "compare", "To approve": "pair", "Promises": "promises"}
ONLY_IMAGES = re.compile(r"(?:\s*!\[[^\[\]]*\]\([^()\s]+\))+\s*")


def no_summary(v):
    return f"<p>{escaped(v['ref'])} was frozen before summaries were required.</p>"


def no_table(v):
    return f"<p>{escaped(v['ref'])} was frozen before this table was required.</p>"


def shown_section(v, k):
    """(heading, body) of section k of the summary as shown, or None: the
    translation, else the section of the original with that name."""
    if v["translation"]:
        return v["translation"]["sections"][k]
    if v["summary"] is None:
        return None
    return next((s for s in v["summary"]["sections"] if s[0] == SUMMARY_SECTIONS[k]), None)


def summary_table(v, k, body):
    """The table of section k that has the columns of the format; in a
    translation the table at the same place."""
    source = next((s[1] for s in (v["summary"] or {}).get("sections", ())
                   if s[0] == SUMMARY_SECTIONS[k]), "")
    columns = list(SUMMARY_COLUMNS[SUMMARY_SECTIONS[k]])
    place = next((i for i, t in enumerate(tables(source)) if t[1] == columns), None)
    return None if place is None else dict(enumerate(tables(body))).get(place)


def joint_table(page, k):
    """(heading, HTML) of one table over all versions. Text beside the table
    of a version stands below."""
    name = SUMMARY_SECTIONS[k]
    columns, groups, beside = list(SUMMARY_COLUMNS[name]), [], []
    for v in page.versions:
        section = shown_section(v, k)
        if section is None:
            continue
        writer, lang = page.writer(v), page.lang(v, True)
        table = summary_table(v, k, section[1])
        if table:
            groups.append((page.name(v, True), lang,
                           [[writer.inline(c) for c in cells] for _, cells in table[2]]))
        rest, waiting = [], table and ("table", table[1], [c for _, c in table[2]])
        for block in text_blocks(section[1]):
            if block == waiting:
                waiting = None
            elif block[0] != "text" or not ONLY_IMAGES.fullmatch(block[1]):
                rest.append(block)
        if rest:
            beside.append(f"<div{lang}>{writer.blocks(rest, 2)}</div>")
    heading, first = name, page.versions[0]
    if page.translated:
        heading, body = first["translation"]["sections"][k]
        found = summary_table(first, k, body)
        columns = found[1] if found else columns
    writer, lang = page.writer(first), page.lang(first, True) if page.translated else ""
    names = [writer.inline(c) for c in columns]
    html = html_table(names, groups, TABLE_STYLES[name]) if groups else ""
    return (f"<h3{lang}>{writer.inline(heading)}</h3>", html.replace(
        "<thead>", f"<thead{lang}>", 1) + "".join(beside))


def summary_images(page):
    """The images of the summaries, each a link to its view."""
    out = []
    for v in page.versions:
        bodies = [s[1] for k in range(4) if (s := shown_section(v, k))]
        for body, path in ((body, p) for body in bodies for p in images_in(body)):
            if not any(image_path(e) == path for e in v["views"]):   # frozen versions only
                alt = re.search(rf"!\[([^\[\]]*)\]\({re.escape(path)}\)", body).group(1)
                out.append(f"<p{page.lang(v)}>{escaped(alt or path)}</p>")
            for n, entry in enumerate(v["views"], 1):
                if image_path(entry) == path:
                    title = escaped(entry.get("title", path))
                    image = page.writer(v).picture(path)
                    out.append(f'<figure{page.lang(v)}><a class="pic" href="#'
                               f'{view_id(v, n)}">{image}</a>'
                               f"<figcaption>{title}</figcaption></figure>")
                    break
    return f'<div class="pics">{"".join(out)}</div>' if out else ""


def view_id(v, n):
    return f"view-{v['slug']}-v{v['n']}-{n}"


def as_list(value):
    return value if isinstance(value, list) else [value] if value else []


def references(value):
    return ", ".join(escaped(x) for x in as_list(value)) or "none"


def version_table(page):
    rows = []
    for i, v in enumerate(page.versions):
        section, meta = shown_section(v, 0), v["meta"]
        about = "see above"
        if i and section is None:
            about = no_summary(v)
        elif i:
            text = page.writer(v).markdown(without_images(section[1]), 3)
            about = f"<div{page.lang(v, True)}>{text}</div>"
        rows.append((f' id="summary-{v["slug"]}-v{v["n"]}"', [
            f'{page.name(v, True)}<span class="tag">{escaped(v["status"])}</span>', about,
            f"<div>Supersedes: {references(meta.get('supersedes'))}</div>"
            f"<div>Basis: {references(meta.get('basis'))}</div>"
            f"<div>Roadmap: {references(meta.get('roadmap'))}</div>",
            f"<code>{v['digest']}</code>"]))
    return "<h3>Versions to approve</h3>" + html_table(
        ["Version", "In short", "Relations", "Fingerprint"], [(None, "", rows)],
        "versions")


def without_images(text):
    return "\n\n".join(part for part in re.split(r"\n\s*\n", text)
                       if not ONLY_IMAGES.fullmatch(part))


def summary_part(page):
    first = page.versions[0]
    section = shown_section(first, 0)
    lead = no_summary(first) if section is None else \
        page.writer(first).markdown(without_images(section[1]), 3)
    lang = page.lang(first, True) if section else ""
    heading = first["translation"]["sections"][0][0] if page.translated \
        else SUMMARY_SECTIONS[0]
    out = [f'<h3 class="unseen"{lang if page.translated else ""}>'
           f'{page.writer(first).inline(heading)}</h3><div class="lead"{lang}>{lead}</div>']
    if any(v["summary"] for v in page.versions):
        changes, approve, promises = (joint_table(page, k) for k in (1, 2, 3))
        out += [*changes, summary_images(page), '<div class="act">', *approve, "</div>",
                *promises]
    return "".join(out) + version_table(page)


def risks_part(page):
    def table(key, columns, css, rows_of):
        """The table over all versions and what stands in place of it."""
        rows, notes = [], []
        for v in page.versions:
            if v[key] is None:
                notes.append(no_table(v))
            elif isinstance(v[key], str):
                notes.append(f"<h4>{page.name(v)}</h4><div{page.lang(v)}>"
                             f"{page.writer(v).markdown(v[key], 3)}</div>")
            else:
                rows += rows_of(v)
        body = html_table(columns, [(None, "", [r for _, r in sorted(
            rows, key=lambda row: row[0])])], css) if rows else ""
        return body + "".join(notes)

    def risks(v):
        writer = page.writer(v)
        for risk, level, response in v["risks"]:
            known = level in LEVELS
            sign = f"{LEVEL_SIGNS[level]} " if known else ""
            css = f"level {level}" if known else "level"
            yield (LEVELS.index(level) if known else len(LEVELS), [
                f'<span class="{css}">{sign}{escaped(level)}</span>',
                in_lang(page, v, writer.inline(risk)),
                in_lang(page, v, writer.inline(response)), page.name(v)])

    def points(v):
        writer = page.writer(v)
        return [(0, [*(in_lang(page, v, writer.inline(c)) for c in cells), page.name(v)])
                for cells in v["open_points"]]

    return (table("risks", [RISKS[1], RISKS[0], RISKS[2], "Version"], "risks", risks)
            + "<h3>Open points</h3>"
            + table("open_points", [*OPEN_POINTS, "Version"], "open", points))


def in_lang(page, v, text):
    return f"<span{page.lang(v)}>{text}</span>"


def findings_part(page):
    if page.findings is None:
        return "<p>No review findings were handed in.</p>"
    return page.writer().markdown(page.findings, 2)


def prose_part(page):
    out = []
    for v in page.versions:
        summary, section = v["translation"] or v["summary"], shown_section(v, 4)
        if summary is None:
            continue
        lang, writer = page.lang(v, True), page.writer(v)
        out.append(f'<h3 id="prose-{v["slug"]}-v{v["n"]}"{lang}>'
                   f'{writer.inline(summary["title"] or v["ref"])}</h3>'
                   f'<p class="note">{page.name(v, True)}</p>')
        if section:
            out.append(f"<div{lang}>{writer.markdown(section[1], 1)}</div>")
    return "".join(out)
