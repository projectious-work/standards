# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The parts that prove it: views, changes, tests, and the full contract."""
import difflib, re
from collections import Counter
from itertools import groupby

from ..foundation import code_spans, level2_sections, read
from ..specs import (
    DIAGRAMS, RANGE, SUMMARY, VERIFICATION, unnumbered,
)
from .approval import no_table, view_id
from .blocks import text_blocks
from .catalog import catalog_html
from .writer import CITATION, english, escaped, escaped_lines, html_table

PAIR_LIMIT = 100000   # pairs of equal words before and after; above it no word is matched
JOURNEY = re.compile(r"([A-Z]+[0-9]+)[ .:]+(.*)")


def fold(label, lang, html):
    return f"<details><summary>{escaped(label)}</summary><div{lang}>{html}</div></details>"


# Views

def view_html(page, v, n, entry, chosen=True):
    title, alt = escaped(entry.get("title", "")), escaped(entry.get("alt", ""))
    image, notice = page.writer(v).picture, ""
    if entry["picture"]:
        path = entry["picture"][0]
        figure = f'<figure><div class="pic">{image(path)}</div></figure>'
    elif entry["source"] is not None:
        if entry.get("kind") in DIAGRAMS:
            notice = '<p lang="en">No current drawing of this diagram. Its source:</p>'
        figure = f'<pre tabindex="0">{escaped_lines(entry["source"])}</pre>'
    else:
        figure = ""
    mark = "" if chosen else english("Not chosen:") + " "
    return (f'<div id="{view_id(v, n)}"{page.lang(v)}><h4>{mark}{title}</h4>{notice}{figure}'
            f'<p class="alt">{alt}</p></div>')


def views_part(page):
    out = []
    for v in page.versions:
        out.append(page.heading("views", v))
        entries = list(enumerate(v["views"], 1))
        if not entries:
            out.append("<p>This version lists no diagrams or screens.</p>")
        others = [(n, e) for n, e in entries if e.get("alternative") is True]
        none = [e for _, e in entries if "none" in e]
        out += [view_html(page, v, n, e) for n, e in entries
                if "none" not in e and (n, e) not in others]
        if others:
            out.append("<h4>Alternatives that were not chosen</h4>")
            out += [view_html(page, v, n, e, chosen=False)
                    for n, e in others]
        if none:
            writer = page.writer(v)
            out.append("<h4>Does not apply</h4>" + html_table(
                ["Kind", "Reason"], [(None, page.lang(v), [
                    [escaped(e.get("kind")), writer.inline(str(e["none"]))]
                    for e in none])], "pair"))
    return "".join(out)


# Changes

def pieces(text):
    """The words of a text, each a tuple of (part, whether it is code)."""
    words, glued, last = [], False, 0
    parts = []
    for start, end, code in code_spans(text):
        parts += [(text[last:start], False), (code, True)]
        last = end
    for part, code in [*parts, (text[last:], False)]:
        shown = part if code else re.sub(r"(?<!\w)\*\*|\*\*(?!\w)", "", part)
        for i, word in enumerate(re.split(r"\s+", shown)):
            glued = glued and i == 0
            if word and glued:
                words[-1] += ((word, code),)
            elif word:
                words.append(((word, code),))
            glued = bool(word) or glued
    return words


def word_marks(old, new):
    """(old, new) as lists of (word, changed)."""
    a, b = pieces(old), pieces(new)
    in_b = Counter(b)
    if sum(count * in_b[word] for word, count in Counter(a).items()) > PAIR_LIMIT:
        return [(w, True) for w in a], [(w, True) for w in b]
    left, right = [], []
    for tag, i, j, k, m in difflib.SequenceMatcher(None, a, b, False).get_opcodes():
        left += [(w, tag != "equal") for w in a[i:j]]
        right += [(w, tag != "equal") for w in b[k:m]]
    return left, right


def marked_html(words, tag, writer):
    """The words with each run of changed ones in an element of its own."""
    out = []
    for changed, run in groupby(words, key=lambda w: w[1]):
        text = " ".join("".join(
            f"<code>{writer.link_ids(part)}</code>" if code else writer.link_ids(part)
            for part, code in word) for word, _ in run)
        out.append(f"<{tag}>{text}</{tag}>" if changed else text)
    return " ".join(out)


def named_ids(text, defined):
    """The IDs that CHANGES.md names, alone or inside a range."""
    named = set(re.findall(rf"(?<![\w-]){CITATION.pattern}(?![\w-])", text))
    for m in RANGE.finditer(text):
        if m.group(2):
            named |= {rid for rid in defined if len(rid) == len(m.group(1))
                      and rid.split("-")[0] == m.group(1).split("-")[0]
                      and m.group(1) <= rid <= m.group(2)}
    return named


def changes_part(page):
    out = []
    for v in page.versions:
        out.append(page.heading("changes", v))
        if v["previous"] is None:
            out.append("<p>First version: everything is new.</p>")
            continue
        out.append(difference(page, v))
        files = [[f"<code>{escaped(f)}</code>", state] for f, state in v["files"]]
        if files:
            out.append("<h4>Files</h4>" + html_table(
                ["File", "What happened"], [(None, "", files)]))
        if "CHANGES.md" in v["texts"]:
            out.append(fold("What the author says about the changes (CHANGES.md)",
                            page.lang(v), page.writer(v).markdown(
                                v["texts"]["CHANGES.md"], 3)))
    return "".join(out)


def difference(page, v):
    """The requirements that differ from the version before."""
    old, new, writer = v["previous"], v["requirements"], page.writer(v)
    named = named_ids(v["texts"].get("CHANGES.md", ""), {**old, **new})

    def head(rid):
        note = "" if rid in named else \
            '<span class="tag" lang="en">Not mentioned in CHANGES.md</span>'
        return writer.inline(f"`{rid}`") + note if rid in new else \
            f'<span class="id">{rid}</span>{note}'

    changed = []
    for rid in new:
        if rid in old and old[rid] != new[rid]:
            before, now = word_marks(old[rid], new[rid])
            changed.append([head(rid), marked_html(before, "del", writer),
                            marked_html(now, "ins", writer)])
    added = [[head(rid), writer.inline(new[rid])] for rid in new if rid not in old]
    removed = [[head(rid), writer.inline(old[rid])] for rid in old if rid not in new]
    out = []
    for title, columns, rows, css in (
            ("Changed", ["ID", "Before", "Now"], changed, "diff"),
            ("Added", ["ID", "Requirement"], added, "short"),
            ("Removed", ["ID", "Requirement"], removed, "short")):
        if rows:
            out.append(f"<h4>{title}</h4>")
            out.append(html_table(columns, [(None, page.lang(v), rows)], css))
    return "".join(out) or "<p>No requirement differs from the version before.</p>"


# Tests

def journey_titles(v):
    found = (JOURNEY.fullmatch(h) for h, _, _ in level2_sections(v["texts"]["journeys.md"]))
    return {m.group(1): m.group(2) for m in found if m}


def with_titles(text, titles):
    """The text of a proof with the title behind each journey."""
    def titled(m):
        title = titles.get(m.group(1))
        return f"{m.group()} ({title})" if title else m.group()
    return re.sub(r"(?<![\w`.-])([A-Z]+[0-9]+)(?:\.[0-9]+)?(?![\w`-])", titled, text)


def tests_part(page):
    out = []
    for v in page.versions:
        text, writer, lang = v["texts"]["journeys.md"], page.writer(v), page.lang(v)
        section = next((s for s in level2_sections(text)
                        if unnumbered(s[0]) == "Verification"), None)
        out.append(page.heading("tests", v))
        if v["proofs"] is None:
            out.append(no_table(v))
        else:
            titles, inner = journey_titles(v), []
            for block in text_blocks(section[2]):
                if block[0] == "table" and block[1] == list(VERIFICATION):
                    rows = [[*(writer.inline(c) for c in cells[:2]),
                             writer.inline(with_titles(cells[2], titles))]
                            for cells in block[2]]
                    inner.append(html_table(block[1], [(None, "", rows)], "proof"))
                else:
                    inner.append(writer.blocks([block], 2))
            out.append(f"<div{lang}>{''.join(inner)}</div>")
            lines = text.splitlines()
            end = section[1] + len(section[2].splitlines())
            text = "\n".join(lines[:section[1] - 1] + lines[end:])
        out.append(fold("Acceptance journeys (journeys.md)", lang,
                        writer.markdown(text, 3, steps=True)))
    return "".join(out)


# Full contract

def requirements_html(page, v):
    """requirements.md with an id at each definition."""
    waiting, titles = dict.fromkeys(v["requirements"]), journey_titles(v)

    def place(rid):
        if rid not in waiting:
            return None
        del waiting[rid]
        return page.target(v, rid)

    def proof(rid):
        found = (v["proofs"] or {}).get(rid, [])
        return "<br>".join(writer.inline(with_titles(p, titles)) for p in found) or \
            '<span lang="en">not stated</span>'

    writer = page.writer(v, proof, place)
    html = writer.markdown(v["texts"]["requirements.md"], 3)
    anchors_left = "".join(f'<span id="{page.target(v, rid)}"></span>' for rid in waiting)
    return f"<div{page.lang(v)}>{anchors_left}{html}</div>"


def files_table(v):
    """Every file the fingerprint covers, and how the page shows it."""
    ways = {"SPEC.toml": "in full"}
    for entry in v["views"]:
        if entry["source"] is not None:
            ways[entry["file"]] = "in full"
        elif entry["picture"]:
            ways[entry["picture"][0]] = "as an image"
            if entry["picture"][0] != entry["file"]:
                ways[entry["file"]] = "<strong>not shown</strong>, only its image"
    ways |= dict.fromkeys(v["texts"], "in full")
    rows = [[f"<code>{escaped(f)}</code>", ways.get(f, "<strong>not shown</strong>")]
            for f in v["all_files"]]
    return "<h4>Files that the approval covers</h4>" + html_table(
        ["File", "On this page"], [(None, "", rows)])


def contract_part(page):
    out = []
    for v in page.versions:
        texts, writer, lang = v["texts"], page.writer(v), page.lang(v)
        summary = [fold(f"Summary ({SUMMARY})", lang, writer.markdown(texts[SUMMARY], 3))] \
            if v["summary"] else []
        out.append(page.heading("contract", v))
        out += summary if v["translation"] else []
        out.append(requirements_html(page, v))
        out += [fold(f"Interface catalog ({name})", lang,
                     catalog_html(name, texts[name], writer.link_ids))
                for name in v["catalogs"]]
        out.append(fold("Background (overview.md)", lang,
                        writer.markdown(texts["overview.md"], 3)))
        out += [] if v["translation"] else summary
        out.append(fold("Description (SPEC.toml)", "", f'<pre tabindex="0">'
                        f'{escaped_lines(read(v["dir"] / "SPEC.toml"))}</pre>'))
        out.append(files_table(v))
    return "".join(out)
