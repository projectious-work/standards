# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The page as a whole: which parts it has, what they share, and its frame."""
import re

from ..foundation import level2_sections
from ..specs import (
    FIRST, KNOWN_PARTS, OPERATED, PART_KINDS, answers_of, present_parts, unnumbered,
)
from ..theme import logo_html, style_hash, theme_css
from .essentials import (
    MAIN_PARTS, open_html, part_html, risks_html, section_place, shown_body, without_images,
)
from .evidence import contract_part, selection_part, wording_part
from .look import embedded_image, view_figure
from .operated import choices_html, frame_parts, proposal_text, prototype_entry
from .script import OPERATED_STYLE, SCRIPT
from .style import STYLE
from .writer import Writer, escaped, lang_of

ARCHITECTURE = ("context", "containers", "components", "network", "data", "flow", "sequence")


class Page:
    """The versions of a page, each with its translation, and the ids of what
    they define."""

    def __init__(self, versions, findings, language, book, theme, hosted=False):
        self.hosted = hosted
        self.versions, self.findings, self.language = versions, findings, language
        self.book, self.theme, self.several = book, theme, len(versions) > 1
        self.sub = "h4" if self.several else "h3"   # headings inside a part
        self.drawings, self.seen, self.targets = 0, [set() for _ in versions], []
        for v in versions:
            v["ref"] = f"{v['slug']}@v{v['n']}"
            v["label"] = str(v["kind"]).capitalize()
            v["parts"] = present_parts(book, v["meta"], findings is not None)
            if not answers_of(v["meta"]):
                kinds = {e.get("kind") for e in v["views"]}
                v["parts"] |= {p: "earlier" for p, k in PART_KINDS.items() if k in kinds}
            self.targets.append({rid: f"{self.place(v)}.{rid}" for rid in v["requirements"]})
        self.parts = [p for p in book["blocks"] if any(p in v["parts"] for v in versions)]
        self.known = {*self.parts, "wording", "selection", "contract"}.union(
            *(t.values() for t in self.targets))

    def place(self, v):
        return f"{v['slug']}.v{v['n']}"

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
            entry = self.view(v, path)
            return entry and (embedded_image(entry["picture"], entry.get("alt", ""))
                              if entry["picture"] else escaped(entry.get("alt", "")))

        def figure(path, alt):
            return self.figure(v, path, alt)

        return Writer(cite, picture, proof, place, figure if v else None)

    def view(self, v, path):
        """The listed view with this file or, in an earlier version, this image."""
        return next((e for e in v["views"] if path in (e.get("file"), e.get("image"))),
                    None) if v else None

    def figure(self, v, path, alt):
        """The view with this file, and the text at its image where it says
        something else than the view."""
        entry = self.view(v, path)
        if entry:
            self.seen[self.position(v)].add(entry.get("file"))
        if not entry:
            return None
        own = [str(entry.get(k, "")).strip() for k in ("alt", "title", "caption")]
        note = "" if alt.strip() in ("", *own) else \
            f'<p class="alt"{self.lang(v)}>{escaped(alt)}</p>'
        return view_figure(self, v, entry) + note

    def target(self, v, rid):
        return self.targets[self.position(v)][rid]

    def position(self, v):
        return next(i for i, o in enumerate(self.versions) if o is v)

    def name(self, v):
        return f'{escaped(v["label"])} <span class="ref">{escaped(v["ref"])}</span>'

    def group(self, v):
        """The heading of a version inside a part, if there are several."""
        return f'<h3 class="of">{self.name(v)}</h3>' if self.several else ""

    def translation_note(self, v):
        return '<p class="tag" lang="en">Translation. The original in the <a href="#contract">' \
            "contract</a> applies.</p>" if v["translation"] else ""


def part_body(page, part):
    if part == "risks":
        return risks_html(page)
    if part == "open":
        return open_html(page)
    if part == "review":
        return page.writer().markdown(page.findings, 2)
    body = "".join(page.group(v) + part_html(page, v, part)
                   for v in page.versions if part in v["parts"])
    return body + choices_html(page, choice_blocks(page)) if part == "decide" else body


def choice_blocks(page):
    """[(version, the text of its choices)] of the versions that offer one."""
    out = []
    for v in page.versions:
        bodies = {part: shown_body(v, part, page.book) for part in OPERATED[1:]
                  if part in v["parts"] and (part != "tuner" or v["tuned"])}
        bodies = {part: body for part, body in bodies.items() if part == "tuner" or body}
        if bodies:
            out.append((v, proposal_text(page, v, bodies)))
    return out


def lead_html(page):
    """The title and the first paragraph of each version."""
    out = []
    for i, v in enumerate(page.versions):
        shown = v["translation"] or v["summary"]
        title = shown["title"] if shown and shown["title"] else v["ref"]
        level, lang, writer = "h2" if i else "h1", page.lang(v, True), page.writer(v)
        text = f'<p lang="en">{escaped(v["ref"])} was frozen before this part was required.</p>'
        place = section_place(v, {FIRST})
        if place is not None:
            text = shown["sections"][place][1]
            text = writer.markdown(text if answers_of(v["meta"]) else without_images(text), 3)
        out.append(f'<{level}{lang}>{writer.inline(title)}</{level}>{page.translation_note(v)}'
                   f'<div class="lead"{lang}>{text}</div>')
    return "".join(out)


def contents_html(page, numbered):
    """The table of contents in groups, each with its own heading."""
    name = {p: page.book["blocks"][p]["name"] for p in page.parts}
    name |= {"wording": "Changes in the wording", "selection": "Why you see these parts"}
    main = [p for p in numbered if p in name and p in MAIN_PARTS]
    drawn = [p for p in numbered if p in ARCHITECTURE]
    rest = [p for p in numbered if p not in main and p not in drawn]
    first = page.versions[0]
    contract = [(page.place(v), v["ref"]) for v in page.versions] if page.several else [
        (f"{page.place(first)}.{n}", unnumbered(h)) for n, (h, _, _) in enumerate(
            level2_sections(first["texts"]["requirements.md"]), 1)]
    groups = [("Essentials", [(p, name[p]) for p in main]),
              ("Architecture", [(p, re.sub(r" \(C4 .*\)", "", name[p])) for p in drawn]),
              ("Background", [(p, name[p]) for p in rest]),
              ("The contract", contract or [("contract", "Text")])]
    return "".join(
        f"<div><b>{title}</b><ul>" + "".join(
            f'<li><a href="#{escaped(target)}">{escaped(text)}</a></li>'
            for target, text in links) + "</ul></div>" for title, links in groups if links)


def section_html(part, name, number, body):
    css = ' class="decide"' if part == "decide" else ""
    return (f'<section id="{part}"{css}><h2><span class="num">{number}</span> {escaped(name)}'
            f"</h2>{body}</section>\n")


def policy(page, styles, scripts):
    """The Content Security Policy: what the page may run and load. A page service with
    scripts of its own decides about everything that the hosted one does not forbid."""
    if page.hosted:
        return "frame-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'"
    run = f"script-src {' '.join(map(style_hash, scripts))}; " if scripts else ""
    return ("default-src 'none'; img-src data:; font-src data:; style-src "
            f"{' '.join(map(style_hash, styles))}; {run}base-uri 'none'; form-action 'none'")


def review_html(page):
    first, look = page.versions[0], theme_css(page.theme)
    title = first["summary"] and (first["translation"] or first["summary"])["title"]
    plain = re.sub(r"[*`]", "", title or first["ref"])
    blocks, essentials, details, numbered = page.book["blocks"], [], [], []
    for area, out in (("essentials", essentials), ("details", details)):
        for part in page.parts:
            if KNOWN_PARTS[part][0] == area:
                numbered.append(part)
                out.append(section_html(part, blocks[part]["name"], len(numbered),
                                        part_body(page, part)))
    extra = [("selection", "Why you see these parts", selection_part)]
    if any(v["previous"] is not None for v in page.versions):
        extra.insert(0, ("wording", "Changes in the wording", wording_part))
    for part, name, make in extra:
        numbered.append(part)
        details.append(section_html(part, name, len(numbered), make(page)))
    notes = []
    if any(v["status"] == "draft" for v in page.versions):
        notes.append("This is a draft. Nothing is approved yet.")
    if page.findings is None:
        notes.append("No review findings were handed in.")
    figures = part_body(page, "figures") if "figures" in page.parts else ""
    theme, operated = page.theme, any(p in v["parts"] for v in page.versions for p in OPERATED)
    # The frame of a prototype inherits this policy, so it names the hashes of the frame too.
    frames = [frame_parts(e) for v in page.versions if "prototype" in v["parts"]
              and (e := prototype_entry(v))]
    styles = [look, STYLE, *([OPERATED_STYLE] if operated else []),
              *dict.fromkeys(style for _, style, _ in frames if style)]
    scripts = [SCRIPT, *dict.fromkeys(run for _, _, run in frames)] if operated else []
    start, more, end = (' class="js-off"', f"\n<style>{OPERATED_STYLE}</style>",
                        f"<script>{SCRIPT}</script>") if operated else ("", "", "")
    return f"""\
<!DOCTYPE html>
<html lang="en"{start}><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{policy(page, styles, scripts)}">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escaped(plain)}</title>
<style id="theme">{look}</style>
<style>{STYLE}</style>{more}</head>
<body><div class="page"><header id="header">{logo_html(theme)}
<p class="note">{" ".join(notes)}</p><p class="note plain-type">This theme brings its own \
typefaces. A prepared typeface can show other letters than the text has. Check that the theme named \
at the end of this page is the approved one.</p>
{lead_html(page)}{figures}</header>
<div class="grid"><nav aria-label="Parts of the page"><div>{contents_html(page, numbered)}</div></nav>
<main>
{"".join(essentials)}<div class="area"><h2>Details</h2><p>For reference. You do not have to read \
them to decide.</p></div>
{"".join(details)}<section id="contract"><div class="area"><h2>The contract</h2><p>Your approval \
covers this version as a whole, identified by its fingerprint. The binding text stands here; the \
parts above explain it.</p></div>
{contract_part(page)}</section></main></div>
<footer>Theme: {escaped(theme["name"])}, {escaped(theme["path"])}, SHA-256 \
<code>{theme["digest"]}</code></footer></div>{end}</body></html>
"""
