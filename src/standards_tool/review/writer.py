# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""HTML of one text: escaped characters, links, citations, and tables."""
import html, re

from ..foundation import code_spans
from .blocks import text_blocks

FORBIDDEN = re.compile(r"[\x01-\x08\x0b-\x1f\x7f-\x9f]")   # in HTML
# Characters that nobody sees, or that turn the direction of a text around: they could
# make a person approve something else than an agent reads. Joiners and variation
# selectors stay where emojis and some scripts need them: single, after a character
# that is not Latin.
JOINERS = "\u200c\u200d\ufe0e\ufe0f"
UNSEEN = ("\u00ad\u034f\u061c\u115f\u1160\u17b4\u17b5\u180b-\u180f\u200b\u200e\u200f"
          "\u2028-\u202e\u2060-\u206f\u2800\u3164\ufe00-\ufe0d\ufeff\uffa0\ufff0-\ufffb"
          "\U0001bca0-\U0001bca3\U0001d173-\U0001d17a\U000e0000-\U000e0fff")
HIDDEN = re.compile(rf"[{UNSEEN}]|(?<![^\x00-\u024f{UNSEEN}{JOINERS}])[{JOINERS}]"
                    rf"|(?<=[\u200c\u200d])[{JOINERS}]")
ONLY_IMAGES = re.compile(r"(?:\s*!\[[^\[\]]*\]\([^()\s]+\))+\s*")
ONE_IMAGE = re.compile(r"!\[([^\[\]]*)\]\(([^()\s]+)\)")
MAX_LABEL = 100   # characters of a column name that each cell repeats
CITATION = re.compile(r"[A-Z]{2,4}-[0-9]{3}")
CODE_LINK_IMAGE = re.compile(
    r"\\([!-/:-@\[-`{-~])"
    r"|(`+)"
    r"|!\[([^\[\]]*)\]\(([^()\s]+)\)"
    r"|\[((?:[^\[\]\\]|\\.)+)\]\(([^()\s]*(?:\([^()\s]*\)[^()\s]*)*)\)", re.S)
STRONG = re.compile(r"\*\*(?=\S)((?:[^*]|\*(?!\*))+?)(?<=\S)\*\*")
EMPHASIS = re.compile(r"(?<![\w*])\*(?=[^\s*])([^*]+?)(?<=\S)\*(?![\w*])"
                    r"|(?<!\w)_(?=[^\s_])([^_]+?)(?<=\S)_(?!\w)")
BOLD_START = re.compile(r"\*\*(?=\S)((?:[^*]|\*(?!\*))+?)(?<=\S)\*\*:?\s*(.*)", re.S)


def seen(text):
    """The text with a visible sign for each character that nobody sees."""
    return HIDDEN.sub(lambda m: f"[U+{ord(m.group()):04X}]", FORBIDDEN.sub("\ufffd", text))


def escaped(text):
    """Text for an element or an attribute."""
    return html.escape(seen(str(text).replace("\0", "\ufffd")))


def lang_of(language):
    return f' lang="{escaped(language)}"'


def html_table(columns, groups, css="", wide=False):
    """A table with one row per entry. groups: [(heading or None, lang, rows)];
    a row is a list of HTML cells, or (attributes, cells). Each cell carries
    the name of its column for narrow screens."""
    names = [html.unescape(re.sub(r"<[^>]*>", "", c)) for c in columns]
    names = [escaped(n if len(n) <= MAX_LABEL else n[:MAX_LABEL] + "\u2026") for n in names]
    focus = ' tabindex="0"' if wide else ""
    out = [f'<div class="scroll"{focus}><table class="{css or "free"}">'
           "<thead><tr>",
           *(f'<th scope="col">{c}</th>' for c in columns), "</tr></thead>"]
    for heading, lang, rows in groups:
        if not rows:
            continue
        out.append(f"<tbody{lang}>")
        if heading:
            out.append(f'<tr class="g"><th scope="colgroup" colspan="{len(columns)}">'
                       f"{heading}</th></tr>")
        for row in rows:
            attributes, cells = row if isinstance(row, tuple) else ("", row)
            out.append(f'<tr{attributes}><th scope="row">{cells[0]}</th>')
            out += [f'<td data-l="{n}">{c}</td>' for n, c in zip(names[1:], cells[1:])]
            out.append("</tr>")
        out.append("</tbody>")
    return "".join(out) + "</table></div>"


def english(text):
    """A word of the page itself between the text of a version."""
    return f'<span lang="en">{text}</span>'


class Writer:
    """Turns the Markdown of one version into HTML.

    cite(ID) gives the id of the definition on the page or None, and cite("#id")
    whether the page has that id; picture(path)
    gives the HTML of a listed image or None, and figure(path, alt) the one of a
    listed view that stands alone;  proof(ID) gives the HTML of the
    cell Proof. With place, the IDs that the text defines get their id."""

    def __init__(self, cite, picture, proof=None, place=None, figure=None):
        self.cite, self.picture, self.proof, self.place = cite, picture, proof, place
        self.figure = figure

    def link_ids(self, text):
        """Escaped text with a link for each ID that the page defines."""
        def link(m):
            target = self.cite(m.group())
            return f'<a href="#{target}">{m.group()}</a>' if target else m.group()
        return re.sub(rf"(?<![\w-]){CITATION.pattern}(?![\w-])", link, escaped(text))

    def inline(self, text, links=True):
        """HTML of a text without blocks; the label of a link has no links."""
        held = []

        def hold(result):
            held.append(result)
            return f"\0{len(held) - 1}\0"

        def special(m):
            if m.group(1):
                return hold(escaped(m.group(1)))
            if m.group(2):
                code = " ".join(codes[m.start()][1].split())
                target = self.cite(code) if links and CITATION.fullmatch(code) else None
                return hold(f'<a class="id" href="#{target}">{code}</a>' if target
                            else f"<code>{escaped(code)}</code>")
            if m.group(4):
                image, alt = self.picture(m.group(4)), escaped(m.group(3).strip())
                if image and alt not in image:
                    image += f' <span class="tag">{alt}</span>'
                return hold(image or escaped(m.group()))
            label, target = self.inline(m.group(5), links=False), m.group(6)
            if target.startswith("#") and self.cite(target):
                return hold(f'<a href="{escaped(target)}">{label}</a>')
            if re.match(r"https:[^\x00-\x20]", target, re.I):
                return hold(f'<a href="{escaped(target)}" rel="noreferrer">{label}</a>')
            return hold(f"{label} ({escaped(target)})")

        def styled(m):
            return hold(f"<strong>{EMPHASIS.sub(italic, m.group(1))}</strong>")

        def italic(m):
            return hold(f"<em>{m.group(1) or m.group(2)}</em>")

        text = text.replace("\0", "\ufffd")
        codes = {start: (end, code) for start, end, code in code_spans(text)}
        out, last, pos = [], 0, 0
        while m := CODE_LINK_IMAGE.search(text, pos):
            pos = m.end()
            if m.group(2) and m.start() not in codes:
                continue
            pos = codes[m.start()][0] if m.group(2) else pos
            out += [text[last:m.start()], special(m)]
            last = pos
        text = html.escape(seen("".join(out) + text[last:]))
        text = EMPHASIS.sub(italic, STRONG.sub(styled, text))
        while held and "\0" in text:
            text = re.sub(r"\0([0-9]+)\0", lambda m: held[int(m.group(1))], text)
        return text

    def markdown(self, text, shift, steps=False):
        """HTML of a Markdown text; its headings go `shift` levels down. With
        steps, numbered lists are the steps of the journey above them."""
        return self.blocks(text_blocks(text), shift, steps)

    def blocks(self, blocks, shift, steps=False):
        out, journey, i = [], "", 0
        while i < len(blocks):
            sort, *content = blocks[i]
            i += 1
            if sort == "heading":
                level = min(6, content[0] + shift)
                m = re.match(r"([A-Z]+[0-9]+)\b", content[1])
                journey = m.group(1) if m else journey if content[0] > 2 else ""
                out.append(f"<h{level}>{self.inline(content[1])}</h{level}>")
            elif sort == "text":
                rows = []
                if self.place and self.defined(content[0]):
                    i -= 1
                    while i < len(blocks) and blocks[i][0] == "text" and \
                            self.defined(blocks[i][1]):
                        end = i + 1
                        while end < len(blocks) and self.belongs(blocks[end]):
                            end += 1
                        rows.append(self.requirement(blocks[i:end], shift))
                        i = end
                    out.append(self.requirement_table(rows))
                elif self.figure and ONLY_IMAGES.fullmatch(content[0]):
                    out += [self.figure(path, alt) or f"<p>{self.inline(f'![{alt}]({path})')}</p>"
                            for alt, path in ONE_IMAGE.findall(content[0])]
                else:
                    out.append(f"<p>{self.inline(content[0])}</p>")
            elif sort == "table":
                out.append(self.table(*content))
            elif sort == "code":
                info = f'<p class="tag">{escaped(content[1])}</p>' if content[1] else ""
                out.append(f'{info}<pre tabindex="0">{escaped_lines(content[0])}</pre>')
            elif sort == "quote":
                out.append(f"<blockquote>{self.blocks(content[0], shift)}</blockquote>")
            else:
                out.append(self.list(*content, shift, journey if steps else None))
        return "".join(out)

    def item(self, blocks, shift):
        """The inside of a list item or a cell: a single paragraph stands bare."""
        if len(blocks) == 1 and blocks[0][0] == "text":
            return self.inline(blocks[0][1])
        return self.blocks(blocks, shift)

    # Lists

    def list(self, number, items, shift, journey):
        if number is not None and journey is not None:
            rows = [[f"{journey}.{n}" if journey else str(n), self.item(item, shift)]
                    for n, item in enumerate(items, number)]
            return html_table([english("Step"), english("What happens")], [(None, "", rows)], "short")
        tops = [item and item[0][0] == "text" and BOLD_START.match(item[0][1])
                for item in items]
        ids = [bool(self.place and top and self.defined(item[0][1]))
               for item, top in zip(items, tops)]
        if not items or not all(tops) and not any(ids):
            return self.plain_list(number, items, shift)
        out, start = [], 0
        sorts = ["id" if rid else "topic" if top else "plain" for rid, top in zip(ids, tops)]
        for end in range(1, len(items) + 1):
            if end == len(items) or sorts[end] != sorts[start]:
                first = None if number is None else number + start
                out.append(self.run(sorts[start], first, items[start:end], tops[start:end],
                                    shift))
                start = end
        return "".join(out)

    def plain_list(self, number, items, shift):
        tag = "ul" if number is None else "ol"
        start = f' start="{number}"' if number not in (None, 1) else ""
        inside = "".join(f"<li>{self.item(item, shift)}</li>" for item in items)
        return f"<{tag}{start}>{inside}</{tag}>"

    def run(self, sort, number, items, tops, shift):
        """Neighbours of one sort in a list: requirements, topics, or others."""
        if sort == "plain":
            return self.plain_list(number, items, shift)
        if sort == "id":
            return self.requirement_table([self.requirement(i, shift) for i in items])
        rows = []
        for item, top in zip(items, tops):
            rest = [("text", top.group(2)), *item[1:]] if top.group(2) else item[1:]
            rows.append([self.inline(top.group(1).rstrip(":.")), self.item(rest, shift)])
        return html_table([english("Topic"), english("Content")], [(None, "", rows)], "pair")

    # Requirements

    def defined(self, text):
        m = BOLD_START.match(text)
        return m.group(1) if m and CITATION.fullmatch(m.group(1)) and \
            text.startswith(f"**{m.group(1)}**") else None

    def belongs(self, block):
        """Whether a block continues the requirement in the paragraph above."""
        if block[0] == "text":
            return not self.defined(block[1])
        if block[0] == "list":
            return not any(item and item[0][0] == "text" and self.defined(item[0][1])
                           for item in block[2])
        return block[0] in ("code", "quote") or block[0] == "table" and not any(
            self.defined(row[0]) for row in block[2])

    def requirement(self, blocks, shift):
        rid = self.defined(blocks[0][1])
        rest = blocks[0][1][len(f"**{rid}**"):].strip()
        body = [("text", rest), *blocks[1:]] if rest else blocks[1:]
        return self.row(rid, [self.item(body, shift)])

    def row(self, rid, cells):
        target = self.place(rid)
        return (f' id="{target}"' if target else "",
                [f'<span class="id">{rid}</span>', *cells, self.proof(rid)])

    def requirement_table(self, rows):
        return html_table([*map(english, ("ID", "Requirement", "Proof"))], [(None, "", rows)], "req")

    def table(self, columns, rows):
        """A table of the source; with IDs in its first column it lists
        requirements and gets the column Proof."""
        ids = [self.defined(row[0]) if self.place else None for row in rows]
        names = [self.inline(c) for c in columns]
        if not any(ids):
            cells = [[self.inline(c) for c in row] for row in rows]
            return html_table(names, [(None, "", cells)], wide=len(columns) > 4)
        out = []
        for rid, row in zip(ids, rows):
            if rid is None:
                out.append([*(self.inline(c) for c in row), ""])
                continue
            extra = row[0].strip()[len(f"**{rid}**"):].strip()
            attributes, cells = self.row(rid, [self.inline(c) for c in row[1:]])
            cells[0] += f" {self.inline(extra)}" if extra else ""
            out.append((attributes, cells))
        return html_table([*names, english("Proof")], [(None, "", out)], wide=len(columns) > 3)


def escaped_lines(text):
    """Preformatted text: HTML drops a first line break, so it is doubled."""
    return ("\n" if text.startswith("\n") else "") + "\n".join(
        escaped(line) for line in text.split("\n"))
