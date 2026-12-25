# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The page as a whole: what its parts share, its header, and its frame."""
import base64, hashlib, re

from ..specs import image_path
from .approval import as_list, findings_part, prose_part, risks_part, summary_part
from .evidence import changes_part, contract_part, tests_part, views_part
from .style import STYLE
from .writer import Writer, escaped, lang_of

PARTS = (("summary", "Summary", summary_part),
         ("risks", "Risks and open points", risks_part),
         ("findings", "Review findings", findings_part),
         ("prose", "The contract in prose", prose_part),
         ("views", "Diagrams and screens", views_part),
         ("changes", "What changed", changes_part),
         ("tests", "How it is tested", tests_part),
         ("contract", "Full contract", contract_part))
IMAGE_TYPES = {"svg": "svg+xml", "png": "png", "jpg": "jpeg", "webp": "webp"}


class Page:
    """The versions of a page, each with its translation, and the ids of what
    they define."""

    def __init__(self, versions, findings, language):
        self.versions, self.findings, self.language = versions, findings, language
        self.targets = []
        for i, v in enumerate(versions):
            v["ref"] = f"{v['slug']}@v{v['n']}"
            v["label"] = str(v["kind"]).capitalize()
            repeated = any(o["slug"] == v["slug"] for o in versions[:i])
            prefix = v["ref"] if repeated else v["slug"]
            self.targets.append({rid: f"{prefix}.{rid}" for rid in v["requirements"]})
        self.known = {part for part, _, _ in PARTS}.union(
            *(t.values() for t in self.targets))
        languages = {v["translation"]["language"] if v["translation"] else None
                     for v in versions}
        self.translated = len(languages) == 1 and None not in languages

    def lang(self, v, translated=False):
        """The attribute lang of the text of a version, or of the summary that
        is shown for it."""
        translation = v["translation"] if translated else None
        return lang_of(translation["language"] if translation else self.language)

    def writer(self, v=None, proof=None, place=None):
        """A writer for the text of a version, or for the findings."""
        own = [i for i, o in enumerate(self.versions) if o is v]
        order = own + [i for i in range(len(self.versions)) if i not in own]

        def cite(rid):
            if rid.startswith("#"):
                return rid[1:] if rid[1:] in self.known else None
            return next((self.targets[i][rid] for i in order
                         if rid in self.targets[i]), None)

        def picture(path):
            entry = next((e for e in v["views"] if image_path(e) == path), None) \
                if v else None
            return entry and image_html(entry)

        return Writer(cite, picture, proof, place)

    def target(self, v, rid):
        return self.targets[self.position(v)][rid]

    def position(self, v):
        return next(i for i, o in enumerate(self.versions) if o is v)

    def name(self, v, note=False):
        """Kind and reference of a version, with the notice of a translation."""
        mark = '<span class="tag" lang="en">Translation. The original in the ' \
            '<a href="#contract">full contract</a> applies.</span>'
        return (f'{escaped(v["label"])} <span class="ref">{escaped(v["ref"])}</span>'
                + (mark if note and v["translation"] else ""))

    def heading(self, part, v):
        return f'<h3 id="{place_of(part, v)}">{self.name(v)}</h3>'


def place_of(part, v):
    return f"{part}-{v['slug']}-v{v['n']}"


def image_html(entry):
    """The embedded image of a view, or its text alternative."""
    alt = escaped(entry.get("alt", ""))
    if not entry["picture"]:
        return alt
    path, data = entry["picture"]
    sort = IMAGE_TYPES[path.rsplit(".", 1)[-1]]
    return (f'<img src="data:image/{sort};base64,{base64.b64encode(data).decode()}" '
            f'alt="{alt}">')


def glance(page):
    """The four figures of the header."""
    versions = page.versions
    new = changed = removed = 0
    for v in versions:
        old, now = v["previous"] or {}, v["requirements"]
        new += sum(rid not in old for rid in now)
        changed += sum(rid in old and old[rid] != now[rid] for rid in now)
        removed += sum(rid not in now for rid in old)
    figures = [f'<a href="#changes"><b>{new}</b> requirements new<br>{changed} changed, '
               f"{removed} removed</a>"]

    def missing(key):
        refs = [v["ref"] for v in versions if v[key] is None]
        return f"not stated for {escaped(', '.join(refs))}" if refs else ""

    def figure(key, part, text):
        stated = [v[key] for v in versions if v[key] is not None]
        lines = [text(stated)] if stated else [part_words[key]]
        figures.append(f'<a href="#{part}">{"<br>".join(filter(None, [*lines, missing(key)]))}'
                       "</a>")

    part_words = {"risks": "Risks", "open_points": "Open points",
                  "proofs": "Requirements with a proof"}

    def risks(stated):
        levels = [row[1] for rows in stated if isinstance(rows, list) for row in rows]
        high, medium, low = (levels.count(k) for k in ("high", "medium", "low"))
        return f"<b>{high}</b> high risks<br>{medium} medium, {low} low"

    def open_points(stated):
        count = sum(len(rows) for rows in stated if isinstance(rows, list))
        return f"<b>{count}</b> open points"

    def proofs(_):
        stated = [v for v in versions if v["proofs"] is not None]
        proven = sum(rid in v["proofs"] for v in stated for rid in v["requirements"])
        total = sum(len(v["requirements"]) for v in stated)
        return f"<b>{proven}</b> of {total} with a proof"

    figure("risks", "risks", risks)
    figure("open_points", "risks", open_points)
    figure("proofs", "tests", proofs)
    return '<ul class="glance">' + "".join(f"<li>{f}</li>" for f in figures) + "</ul>"


def review_html(page):
    first = page.versions[0]
    shown_summary = first["translation"] or first["summary"]
    title = shown_summary["title"] if shown_summary and shown_summary["title"] \
        else first["ref"]
    about = ["Contract for approval"]
    for key in ("status", "roadmap"):
        values = [x for v in page.versions for x in as_list(v["meta"].get(key))]
        about += dict.fromkeys(escaped(x) for x in values)
    line = " \u00b7 ".join(about)
    plain = re.sub(r"[*`]", "", title)
    links = "".join(f'<li><a href="#{part}">{name}</a></li>' for part, name, _ in PARTS)
    body = "".join(f'<section id="{part}"><h2>{name}</h2>{make(page)}</section>\n'
                   for part, name, make in PARTS)
    allowed = base64.b64encode(hashlib.sha256(STYLE.encode()).digest()).decode()
    return f"""\
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; \
style-src 'sha256-{allowed}'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escaped(plain)}</title>
<style>{STYLE}</style></head>
<body><header id="header"><div class="wrap"><p class="kind">{line}</p>
<h1{page.lang(first, True)}>{page.writer(first).inline(title)}</h1>
{glance(page)}</div></header>
<div class="wrap grid"><nav aria-label="Parts of the page"><ul>{links}</ul></nav>
<main>
{body}</main></div></body></html>
"""
