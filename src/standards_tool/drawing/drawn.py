# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""A drawing as SVG. Colors come from the classes of the page."""
import html

from ..foundation import seen
from .fields import (
    BELOW_ROOM, BESIDE_ROOM, LANE_ROOM, NAME_ROOM, TEXT_ROOM, broken, line_words, text_width, zone_words,
)
from .plan import route

# Sizes in units of the picture; a text is 14 high, its name 16.
BOX_W, GAP_W, BOX_H, GAP_H, EDGE = 178, 134, 148, 58, 14
STRIP, ZONE_HEAD, LINE_H = 16, 48, 17
ZONE_EDGE = 8      # between a box and the frame of its zone; a strip runs outside of it
CORNER_END = 28    # a line with a corner ends this far beside the middle of a row
LANE_W, HEAD_H = 206, 92
WIDE = 900   # a wider picture keeps its size and scrolls


def drawn_text(value):
    return html.escape(seen(str(value)), quote=True)


def likely_width(text, size):
    """A generous guess of the width of a text in a system typeface."""
    return size * sum(1 if text_width(c) > 1 or c in "mwMW@%\u2014" else 0.74 if c.isupper()
                      else 0.32 if c in "iljtfr .,:;|!'()" else 0.6 for c in text)


def text_lines(lines, x, y, css, anchor="middle", room=None, size=14):
    """Lines of text, the first with its base line at y. A line that may be
    wider than the room is drawn exactly as wide as the room."""
    lines = [seen(line) for line in lines]
    spans = "".join(
        f'<tspan x="{x:g}" y="{y + i * LINE_H:g}"'
        + (f' textLength="{room:g}" lengthAdjust="spacingAndGlyphs"'
           if room and likely_width(line, size) > room else "")
        + f">{drawn_text(line)}</tspan>" for i, line in enumerate(lines))
    return f'<text class="{css}" text-anchor="{anchor}">{spans}</text>' if lines else ""


def box_svg(box, x, y, w, h):
    role = box.get("role", "")
    names, texts = broken(box["name"], NAME_ROOM[0]), broken(box.get("text", ""), TEXT_ROOM[0])
    kinds = [box["type"]] if box.get("type") else []
    css = "node" + (f" {role}" if role else "") + (" new" if box.get("new") else "")
    if role == "decision":
        shape = f'<path d="M{x:g} {y + h / 2:g} {x + 14:g} {y:g}H{x + w - 14:g}' \
                f'L{x + w:g} {y + h / 2:g} {x + w - 14:g} {y + h:g}H{x + 14:g}z"/>'
    else:
        shape = f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" ' \
                + ('rx="26"/>' if role == "person" else "/>")
    high = LINE_H * (len(names) + len(kinds) + len(texts)) + (6 if texts else 0)
    top, mid = y + (h - high) / 2 + 13, x + w / 2
    out = [shape, text_lines(names, mid, top, "nn", room=w - 14, size=17)]
    top += LINE_H * len(names)
    out.append(text_lines(kinds, mid, top, "ny", room=w - 14))
    top += LINE_H * len(kinds) + 6
    out.append(text_lines(texts, mid, top, "nx", room=w - 14))
    if box.get("new"):
        out.append(f'<rect class="tab" x="{x + w - 46:g}" y="{y - 10:g}" width="38" '
                   'height="19"/>'
                   + text_lines(["new"], x + w - 27, y + 4, "tt"))
    return f'<g class="{css}">{"".join(out)}</g>'


def framed(name, title, width, height, body):
    """The whole picture with its arrow heads. `name` keeps their ids apart."""
    heads = "".join(
        f'<marker id="{drawn_text(name)}-{css}" viewBox="0 0 10 10" refX="9" refY="5" '
        'markerWidth="9" markerHeight="9" markerUnits="userSpaceOnUse" '
        f'orient="auto-start-reverse"><path class="head {css}" d="M0 0 10 5 0 10z"/></marker>'
        for css in ("old", "new"))
    css = "drawing wide" if width > WIDE else "drawing"
    return (f'<svg class="{css}" viewBox="0 0 {width:g} {height:g}" '
            f'width="{width:g}" height="{height:g}" role="img" '
            f'aria-label="{drawn_text(title)}"><defs>{heads}</defs>{body}</svg>')


def line_svg(name, line, path):
    css = "new" if line.get("new") else "old"
    ends = f'marker-end="url(#{drawn_text(name)}-{css})"'
    if line.get("both"):
        ends += f' marker-start="url(#{drawn_text(name)}-{css})"'
    dashed = " reply" if line.get("reply") else ""
    return f'<path class="edge {css}{dashed}" d="{path}" {ends}/>'


def draw_svg(drawing, name, title):
    """The SVG of a drawing that load_drawing accepted."""
    return (draw_lanes if drawing["kind"] == "sequence" else draw_grid)(drawing, name, title)


def draw_grid(drawing, name, title):
    boxes, zones = {b["id"]: b for b in drawing["node"]}, drawing["zone"]
    columns = 1 + max([b["column"] for b in boxes.values()]
                      + [z["columns"][1] for z in zones])
    last = max([b["row"] + b.get("height", 1) - 1 for b in boxes.values()]
               + [z["rows"][1] for z in zones])
    heads = {z["rows"][0] for z in zones}   # rows above which a zone has its name
    side = EDGE + (18 if zones else 0)
    tops, y = [], EDGE
    for r in range(last + 1):
        y += ZONE_HEAD if r in heads else 0
        tops.append(y)
        y += BOX_H + GAP_H
    width = 2 * side + columns * BOX_W + (columns - 1) * GAP_W
    height = y - GAP_H + EDGE + (18 if zones else 0)

    def left(c):
        return side + c * (BOX_W + GAP_W)

    def area(box):
        end = tops[box["row"] + box.get("height", 1) - 1] + BOX_H
        return left(box["column"]), tops[box["row"]], BOX_W, end - tops[box["row"]]

    out, texts = [], []
    for zone in zones:
        (c1, c2), (r1, r2) = zone["columns"], zone["rows"]
        x, top = left(c1) - ZONE_EDGE, tops[r1] - ZONE_HEAD + 4
        css = "zone border" if zone.get("trust_boundary") else "zone"
        out.append(f'<rect class="{css}" x="{x:g}" y="{top:g}" '
                   f'width="{left(c2) + BOX_W + ZONE_EDGE - x:g}" '
                   f'height="{tops[r2] + BOX_H + ZONE_EDGE - top:g}"/>')
        # The name covers a vertical line that enters the zone.
        texts.append(text_lines(broken(zone_words(zone), 22 * (c2 - c1 + 1)), x + 8, top + 16,
                                "zt", "start", left(c2) + BOX_W - x - 8, 15))
    for line in drawing["link"]:
        path, label = line_path(line, boxes, area, tops, zones)
        out.append(line_svg(name, line, path))
        texts.append(label)
    out += [box_svg(b, *area(b)) for b in boxes.values()]
    return framed(name, title, width, height, "".join(out + texts))


def under_zone_name(box, zones):
    """Whether the name of a zone stands directly above a box."""
    return any(z["rows"][0] == box["row"] and
               z["columns"][0] <= box["column"] <= z["columns"][1] for z in zones)


def line_path(line, boxes, area, tops, zones):
    """(path, text) of a line between two boxes."""
    a, b = boxes[line["from"]], boxes[line["to"]]
    (ax, ay, aw, ah), (bx, by, bw, bh) = area(a), area(b)
    sort, start, end = route(a, b)
    css = "el new" if line.get("new") else "el"
    if sort == "below":
        x = ax + aw / 4   # so that the text ends before the strip beside the column
        first, last = (ay + ah, by) if by > ay else (ay, by + bh)
        lines = broken(line_words(line), BELOW_ROOM[0])
        near = first + 22 if by > ay else first - 16 - LINE_H * (len(lines) - 1)
        if by < ay and under_zone_name(a, zones):
            near -= ZONE_HEAD - 14
        return (f"M{x:g} {first:g}V{last:g}",
                text_lines(lines, x + 9, near, css, "start", 3 * aw / 4 + STRIP - 15))
    right = bx > ax
    first, last = (ax + aw, bx) if right else (ax, bx + bw)
    y = tops[start] + BOX_H / 2
    path = f"M{first:g} {y:g}H{last:g}"
    if sort == "corner":
        turn = last - STRIP if right else last + STRIP
        # Beside the middle, where a line from this box may leave.
        beside = -CORNER_END if end > start else CORNER_END
        slope = 14 * CORNER_END / (BOX_H / 2) if b.get("role") == "decision" else 0
        last += slope if right else -slope
        path = f"M{first:g} {y:g}H{turn:g}V{tops[end] + BOX_H / 2 + beside:g}H{last:g}"
    lines = broken(line_words(line), BESIDE_ROOM[0])
    mid = first + (GAP_W / 2 if right else -GAP_W / 2)
    return path, text_lines(lines, mid, y - 8 - LINE_H * (len(lines) - 1), css,
                            room=GAP_W - 2 * STRIP)


def draw_lanes(drawing, name, title):
    boxes, lines = drawing["participant"], drawing["message"]
    lane = {b["id"]: EDGE + LANE_W * i + BOX_W / 2 for i, b in enumerate(boxes)}
    out, y = [], EDGE + 6 + HEAD_H + 14
    for line in lines:
        x1, x2 = lane[line["from"]], lane[line["to"]]
        distance = max(round(abs(x1 - x2) / LANE_W), 1)
        words = broken(line_words(line), LANE_ROOM[0] * distance)
        css = "el new" if line.get("new") else "el"
        y += LINE_H * len(words) + 12
        out.append(text_lines(words, min(x1, x2) + 9, y - 7 - LINE_H * (len(words) - 1),
                              css, "start", LANE_W * distance - 20))
        if x1 == x2:
            out.append(line_svg(name, line, f"M{x1:g} {y:g}h34v18h-34"))
            y += 18
        else:
            out.append(line_svg(name, line, f"M{x1:g} {y:g}H{x2:g}"))
        y += 10
    bottom = y + 14
    own = any(m["from"] == m["to"] == boxes[-1]["id"] for m in lines)
    width = 2 * EDGE + LANE_W * (len(boxes) - 1) + BOX_W + (LANE_W - BOX_W / 2 if own else 0)
    stems = [f'<path class="lane" d="M{x:g} {EDGE + 6 + HEAD_H:g}V{bottom:g}"/>'
             for x in lane.values()]
    heads = [box_svg(b, lane[b["id"]] - BOX_W / 2 + 6, EDGE + 6, BOX_W - 12, HEAD_H)
             for b in boxes]
    return framed(name, title, width, bottom + EDGE, "".join(stems + out + heads))


def link_rows(drawing):
    """The lines of a drawing for a table: (from, to, line, crosses a trust boundary)."""
    names = {b["id"]: b["name"] for b in drawing.get("node", drawing.get("participant"))}
    boxes = {b["id"]: b for b in drawing.get("node", ())}
    borders = [z for z in drawing.get("zone", ()) if z.get("trust_boundary")]

    def zones_of(key):
        box = boxes[key]
        return [z["columns"][0] <= box["column"] <= z["columns"][1]
                and z["rows"][0] <= box["row"] <= z["rows"][1] for z in borders]

    return [(names[m["from"]], names[m["to"]], m,
             bool(borders) and zones_of(m["from"]) != zones_of(m["to"]))
            for m in drawing.get("link", drawing.get("message"))]
