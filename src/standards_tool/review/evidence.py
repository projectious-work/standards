# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The parts that prove it: the changes in the wording and the contract."""
import difflib, re
from collections import Counter
from itertools import groupby

from ..foundation import code_spans, heading_of, level2_sections, read, strip_fences
from ..specs import (
    FIRST, KNOWN_PARTS, OPTIONAL, PART_KINDS, PROMISES, PROSE, RANGE, SUMMARY, VALUES,
    VERIFICATION, answers_of, unnumbered,
)
from .blocks import text_blocks
from .catalog import catalog_html
from .essentials import earlier, part_place, section_place
from .look import fold, views_html
from .writer import CITATION, escaped, escaped_lines, html_table

PAIR_LIMIT = 100000   # pairs of equal words before and after; above it no word is matched
OWN_SOURCE = ("risks", "open", "review")   # parts that do not come from summary.md
JOURNEY = re.compile(r"([A-Z]+[0-9]+)[ .:]+(.*)")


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


def wording_part(page):
    out = []
    for v in page.versions:
        if v["previous"] is None:
            continue
        out.append(page.group(v))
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
            out.append(f"<{page.sub}>{title}</{page.sub}>")
            out.append(html_table(columns, [(None, page.lang(v), rows)], css))
    return "".join(out) or "<p>No requirement differs from the version before.</p>"


# The answers

def selection_part(page):
    """Every question with its answer and the parts that follow from it."""
    out = []
    for v in page.versions:
        out.append(page.group(v))
        answers, rows = answers_of(v["meta"]), []
        if not answers:
            out.append(earlier(v))
            continue
        for question, text in page.book["questions"].items():
            value = answers.get(question)
            parts = [b["name"] for part, b in page.book["blocks"].items()
                     if KNOWN_PARTS[part][1] == question]
            if value is True:
                answer = '<span class="badge good">Yes</span>'
            elif question not in answers:
                asked = question in OPTIONAL and v["status"] != "frozen"
                answer = f'<span class="badge plain">not {"answered" if asked else "asked"}</span>'
            else:
                answer = '<span class="badge plain">No</span>'
                if isinstance(value, str):
                    answer += f" <span{page.lang(v)}>{page.writer(v).inline(value)}</span>"
            rows.append((value is not True, [escaped(text), answer, escaped(", ".join(parts))]))
        rows += [(True, [escaped(q), escaped(value if isinstance(value, str) else
                                             "Yes" if value else "No"), ""])
                 for q, value in answers.items() if q not in page.book["questions"]]
        rows.sort(key=lambda r: r[0])
        out.append(html_table(["Question to the contract", "Answer", "Parts of the page"],
                              [(None, "", [r for _, r in rows])], "answers"))
        follow = [f"<li>{escaped(page.book['blocks'][part]['name'])}: "
                  f"{escaped(page.book['blocks'][why[1]]['name'])} needs it</li>"
                  for part, why in v["parts"].items() if why[0] == "part"]
        if follow:
            out.append(f"<p>Also on the page:</p><ul>{''.join(follow)}</ul>")
    return "".join(out)


# The contract

def journey_titles(v):
    found = (JOURNEY.fullmatch(h) for h, _, _ in level2_sections(v["texts"]["journeys.md"]))
    return {m.group(1): m.group(2) for m in found if m}


def with_titles(text, titles):
    """The text of a proof with the title behind each journey."""
    def titled(m):
        title = titles.get(m.group(1))
        return f"{m.group()} ({title})" if title else m.group()
    return re.sub(r"(?<![\w`.-])([A-Z]+[0-9]+)(?:\.[0-9]+)?(?![\w`-])", titled, text)


def journeys_html(page, v):
    """journeys.md: the proofs and the acceptance journeys."""
    text, writer, titles = v["texts"]["journeys.md"], page.writer(v), journey_titles(v)
    section = next((s for s in level2_sections(text)
                    if unnumbered(s[0]) == "Verification"), None)
    inner = []
    if section and v["proofs"] is not None:
        for block in text_blocks(section[2]):
            if block[0] == "table" and block[1] == list(VERIFICATION):
                rows = [[*(writer.inline(c) for c in cells[:2]),
                         writer.inline(with_titles(cells[2], titles))] for cells in block[2]]
                inner.append(html_table(block[1], [(None, "", rows)], "proof"))
            else:
                inner.append(writer.blocks([block], 2))
        lines = text.splitlines()
        end = section[1] + len(section[2].splitlines())
        text = "\n".join(lines[:section[1] - 1] + lines[end:])
    else:
        inner.append(earlier(v))
    return "".join(inner) + writer.markdown(text, 3, steps=True)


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
    text = v["texts"]["requirements.md"]
    sections, lines = level2_sections(text), text.splitlines()
    out = [writer.markdown("\n".join(lines[:sections[0][1] - 1] if sections else lines), 3)]
    out += [f'<h3 id="{page.place(v)}.{n}">{n}. {writer.inline(unnumbered(name))}</h3>'
            f"{writer.markdown(body, 2)}" for n, (name, _, body) in enumerate(sections, 1)]
    anchors_left = "".join(f'<span id="{page.target(v, rid)}"></span>' for rid in waiting)
    return f"<div{page.lang(v)}>{anchors_left}{''.join(out)}</div>"


def files_table(v):
    """Every file the fingerprint covers, and how the page shows it."""
    ways = {"SPEC.toml": "in full"}
    for entry in v["views"]:
        if entry["earlier"]:
            ways[entry["earlier"][0]] = "as an image"
        if entry["drawing"]:
            ways[entry["file"]] = "as a drawing, as a table, and in full"
        elif entry["source"] is not None:
            ways[entry["file"]] = "in full"
        elif entry["picture"]:
            ways[entry["picture"][0]] = "as an image"
            if entry["picture"][0] != entry["file"]:
                ways[entry["file"]] = "<strong>not shown</strong>, only its image"
        ways |= dict.fromkeys(entry["program"] or (), "in full")
    ways |= dict.fromkeys(v["texts"], "in full")
    rows = [[f"<code>{escaped(f)}</code>", ways.get(f, "<strong>not shown</strong>")]
            for f in v["all_files"]]
    return "<h4>Files that the approval covers</h4>" + html_table(
        ["File", "On this page"], [(None, "", rows)])


def data_table(page, v):
    """What identifies a version."""
    def names(key):
        value = v["meta"].get(key)
        return ", ".join(map(escaped, value if isinstance(value, list) else [value]
                             if value else [])) or "none"
    rows = [["Name", page.name(v)], ["Status", escaped(v["status"])],
            ["Fingerprint", f"<code>{v['digest']}</code><br>The fingerprint changes with every "
             "letter of the contract. It shows later that exactly this text was approved."],
            ["Supersedes", names("supersedes")], ["Basis", names("basis")],
            ["Roadmap", names("roadmap")]]
    return html_table(["Data", "Value"], [(None, "", rows)], "pair")


def summary_section(v, name, translated=False):
    """The body of a section of the summary by its English name, or None."""
    for i, (heading, body) in enumerate(v["summary"]["sections"] if v["summary"] else ()):
        if heading == name:
            return v["translation"]["sections"][i][1] if translated else body
    return None


def rest_of_summary(page, v):
    """The text of summary.md that stands nowhere else on the page: before the
    first section, and sections that no part shows."""
    if v["summary"] is None or v["translation"] or not answers_of(v["meta"]):
        return ""   # the whole file stands on the page
    text, sections = v["summary"]["text"], level2_sections(v["summary"]["text"])
    lines, plain = text.splitlines(), strip_fences(text).splitlines()
    lines = lines[:sections[0][1] - 1] if sections else lines
    if v["summary"]["title"]:
        del lines[next(i for i, line in enumerate(plain) if heading_of(line))]
    used = {section_place(v, {name}) for name in (FIRST, PROSE, PROMISES)}
    used |= {part_place(v, p, page.book) for p in v["parts"] if p not in OWN_SOURCE}
    rest = "\n".join(lines) + "".join(f"\n\n## {name}\n\n{body}" for i, (name, _, body)
                                     in enumerate(sections) if i not in used)
    return f"<h3>Further text of {SUMMARY}</h3><div{page.lang(v)}>" \
        f"{page.writer(v).markdown(rest, 2)}</div>" if rest.strip() else ""


def told(page, v, translated=False):
    """The prose of the contract and its promises."""
    out, lang = [], page.lang(v, translated)
    for name, css in ((PROSE, ""), (PROMISES, "promises")):
        body = summary_section(v, name, translated)
        out.append(f"<h3>{name}</h3>")
        if body is None:
            out.append(earlier(v))
            continue
        writer = page.writer(v)
        parts = [html_table([writer.inline(c) for c in block[1]], [(None, "", [
            [writer.inline(c) for c in row] for row in block[2]])], css)
            if css and block[0] == "table" and len(block[1]) == 2
            else writer.blocks([block], 2) for block in text_blocks(body)]
        out.append(f"<div{lang}>{''.join(parts)}</div>")
    return "".join(out)


def other_views(page, v):
    """The views that no part shows."""
    shown_kinds = {PART_KINDS[p] for p in v["parts"] if p in PART_KINDS}
    seen_files = page.seen[page.position(v)]
    left = [(n, e) for n, e in enumerate(v["views"], 1) if e.get("kind") not in shown_kinds
            and "none" not in e and (e.get("file") not in seen_files
                                     or e.get("alternative") is True)]
    none = [[escaped(e.get("kind")), page.writer(v).inline(str(e["none"]))]
            for e in v["views"] if "none" in e and e.get("kind") not in shown_kinds]
    out = views_html(page, v, left, "h4")
    if none:
        out += html_table(["Does not apply", "Reason"], [(None, page.lang(v), none)], "pair")
    return f"<h3>Further pictures</h3>{out}" if out else ""


def operated_files(page, v):
    """values.toml and the programs of prototypes as text."""
    def raw(name, text):
        return f'<p class="tag">{escaped(name)}</p><pre tabindex="0">{escaped_lines(text)}</pre>'

    out = []
    if VALUES in v["texts"]:
        unused = "" if "tuner" in v["parts"] else (
            "<p>This file has no effect: the question 'tuning' is not answered with yes.</p>")
        out.append(fold(f"Texts, values, and examples ({VALUES})", "",
                        unused + raw(VALUES, v["texts"][VALUES])))
    out += [fold("Program of the prototype", "", "".join(
        raw(name, text) for name, text in e["program"].items()))
        for e in v["views"] if e["program"]]
    return out


def contract_part(page):
    out = []
    for v in page.versions:
        texts, writer, lang = v["texts"], page.writer(v), page.lang(v)
        if v["translation"]:
            out.append(page.translation_note(v) + told(page, v, True))
        inner = [data_table(page, v), told(page, v), requirements_html(page, v),
                 "<h3>How it is tested</h3>", f"<div{lang}>{journeys_html(page, v)}</div>",
                 other_views(page, v), "<h3>Formats, decisions, and files</h3>"]
        inner += [fold(f"Interface catalog ({name})", lang,
                       catalog_html(name, texts[name], writer.link_ids))
                  for name in v["catalogs"]]
        inner += operated_files(page, v)
        inner.append(fold("Background (overview.md)", lang,
                          writer.markdown(texts["overview.md"], 3)))
        if v["summary"] and (v["translation"] or not answers_of(v["meta"])):
            inner.append(fold(f"Summary ({SUMMARY})", lang, writer.markdown(texts[SUMMARY], 3)))
        inner.append(rest_of_summary(page, v))
        if v["previous"] is None and "CHANGES.md" in texts:
            inner.append(f"<h3>CHANGES.md</h3><div{lang}>"
                         f"{writer.markdown(texts['CHANGES.md'], 3)}</div>")
        raw = ["SPEC.toml", *dict.fromkeys(e["file"] for e in v["views"] if e["drawing"])]
        inner.append(fold("Description (SPEC.toml) and data of the drawings", "", "".join(
            f'<p class="tag">{escaped(f)}</p><pre tabindex="0">'
            f'{escaped_lines(read(v["dir"] / f))}</pre>' for f in raw)))
        inner.append(files_table(v))
        out.append(f'<div class="bound" id="{page.place(v)}"><p class="edge-of"><b>The contract '
                   f'begins here</b> <span>{page.name(v)}</span></p><div class="inside">'
                   '<p class="note">Everything inside this frame belongs to the contract.</p>'
                   f'{"".join(inner)}</div><p class="edge-of"><b>The contract ends here</b>'
                   "</p></div>")
    return "".join(out)
