# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Pictures on the page: drawings with their table, screens, and earlier diagrams."""
import base64

from ..drawing import draw_svg, link_rows
from ..specs import DIAGRAMS
from .writer import english, escaped, escaped_lines, html_table

IMAGE_TYPES = {"svg": "svg+xml", "png": "png", "jpg": "jpeg", "webp": "webp"}
NEW = '<span class="badge new" lang="en">new</span>'


def fold(label, lang, html):
    return f"<details><summary>{escaped(label)}</summary><div{lang}>{html}</div></details>"


def view_id(v, n):
    return f"view-{v['slug']}-v{v['n']}-{n}"


def embedded_image(picture, alt):
    path, data = picture
    sort = IMAGE_TYPES[path.rsplit(".", 1)[-1]]
    return (f'<img src="data:image/{sort};base64,{base64.b64encode(data).decode()}" '
            f'alt="{escaped(alt)}">')


def drawing_table(entry):
    """The connections of a drawing as a table; open for a network."""
    network, rows = entry["kind"] == "network", []
    for first, last, line, crosses in link_rows(entry["drawing"]):
        row = [escaped(first), escaped(last),
               escaped(line["text"]) + (f" {NEW}" if line.get("new") else "")]
        if network:
            row += ["both ways" if line.get("both") else "one way",
                    *(escaped(line[f]) for f in ("protocol", "port", "sign_in", "data")),
                    "yes" if crosses else "no"]
        rows.append(row)
    columns = ["From", "To", "What happens"]
    if network:
        columns += ["Direction", "Protocol", "Port", "Sign-in", "Data",
                    "Crosses a trust boundary"]
    if not rows:
        return ""
    table = html_table(columns, [(None, "", rows)], "network" if network else "links",
                       wide=network)
    return table if network else fold("The same connections as a table", ' lang="en"', table)


def picture_of(page, entry):
    """The picture of a view without its title: a drawing, an image, or text."""
    title = str(entry.get("title", ""))
    if entry["drawing"]:
        page.drawings += 1
        svg = draw_svg(entry["drawing"], f"d{page.drawings}", str(entry.get("alt", title)))
        return (f'<div class="canvas" tabindex="0" role="region" '
                f'aria-label="{escaped(title)} {page.drawings}">{svg}</div>')
    if entry["picture"]:
        after = embedded_image(entry["picture"], entry.get("alt", ""))
        if not entry["earlier"]:
            return f'<div class="pic">{after}</div>'
        before = embedded_image(entry["earlier"], entry.get("before_alt", ""))
        return ('<div class="pair-of">'
                f'<div><b lang="en">Before</b><div class="pic">{before}</div></div>'
                f'<div><b lang="en">After</b><div class="pic">{after}</div></div></div>')
    if entry["source"] is not None:
        notice = '<p lang="en">No current drawing of this diagram. Its source:</p>' \
            if entry.get("kind") in DIAGRAMS else ""
        return f'{notice}<pre tabindex="0">{escaped_lines(entry["source"])}</pre>'
    return f'<p>{escaped(entry.get("alt", ""))}</p>'


def view_figure(page, v, entry, heading=""):
    """A view with its caption and, for a drawing, its table."""
    title, caption = escaped(entry.get("title", "")), escaped(entry.get("caption", ""))
    top = f"<{heading}>{title}</{heading}>" if heading else \
        f'<p class="view-title">{title}</p>' if title else ""
    under = f"<figcaption>{caption}</figcaption>" if caption else ""
    alt = f'<p class="alt">{escaped(entry.get("alt", ""))}</p>' \
        if heading and not entry["drawing"] else ""
    table = drawing_table(entry) if entry["drawing"] else ""
    return (f"<div{page.lang(v)}>{top}<figure>{picture_of(page, entry)}{under}</figure>"
            f"{alt}{table}</div>")


def views_html(page, v, entries, heading):
    """Views one below the other: the chosen ones, then the alternatives. heading
    is the tag of their titles."""
    chosen = [(n, e) for n, e in entries if e.get("alternative") is not True]
    others = [(n, e) for n, e in entries if e.get("alternative") is True]
    out = [f'<div id="{view_id(v, n)}">{view_figure(page, v, e, heading)}</div>'
           for n, e in chosen]
    if others:
        out.append(f"<{heading}>Alternatives that were not chosen</{heading}>")
        out += [f'<div id="{view_id(v, n)}" class="unchosen"><p>{english("Not chosen")}</p>'
                f"{view_figure(page, v, e, heading)}</div>" for n, e in others]
    return "".join(out)
