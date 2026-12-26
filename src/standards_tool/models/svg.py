# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The Pareto chart and the matrix as SVG text."""
import html, math, re

from .values import OVERALL, PRICE_VIEW

STATES = {"efficient": "efficient", "dominated": "dominated",
          "not-compared": "not compared"}
WEIGHTS = {"closed": "closed weights", "open": "open weights"}
PRICE_NOTE = ("Price view: shows token prices, not the cost of a task. "
              "Higher reasoning levels use more tokens.")
PLAN_NOTE = ("Subscription: the token price only hints at how fast a model uses up "
             "the allowance; the provider's limits decide.")
LINE_NOTE = ("The solid line joins the efficient models with closed weights, the dashed "
             "line those with open weights. A hollow mark is a model that is not usable "
             "here; a ring marks a model in use.")
COLORS = {  # role in the rules below: role of the theme
    "bg": "ground", "ink": "ink", "soft": "soft", "line": "line", "main": "series-1",
    "open": "series-2", "rest": "series-3", "used": "accent"}
COLOR_RULES = """\
.mc .bg { fill: BG; }
.mc text { fill: INK; }
.mc .soft { fill: SOFT; }
.mc .grid { stroke: LINE; }
.mc .front { stroke: MAIN; }
.mc .front.open { stroke: OPEN; }
.mc .efficient { fill: MAIN; stroke: MAIN; }
.mc .efficient.open { fill: OPEN; stroke: OPEN; }
.mc .dominated, .mc .not-compared { fill: REST; stroke: REST; }
.mc .hollow, .mc .efficient.hollow { fill: BG; }
.mc .fallback { fill: none; stroke: REST; }
.mc .ring { fill: none; stroke: USED; }
.mc .default { fill: MAIN; fill-opacity: .16; stroke: USED; }
"""
MARK_RULE = ".mc .mark { stroke: SOFT; }\n"


def colored(theme, mode, rules=COLOR_RULES):
    """The color rules of the light (0) or dark (1) appearance."""
    return re.sub(r"[A-Z]{2,}", lambda m: theme["color"][COLORS[m[0].lower()]][mode], rules)


def svg_style(theme, marks=False):
    """The style of a drawing. Its colors are plain values and not variables, so that
    the SVG files also work in programs that know no variables."""
    def font(use):
        return ", ".join(f'"{n}"' for n in theme["font"][use]) + ", system-ui, sans-serif"
    extra = f"""\
.mc .mark {{ stroke-width: 1.5; stroke-dasharray: 1.5 4; fill: none; }}
{colored(theme, 0, MARK_RULE)}@media (prefers-color-scheme: dark) {{
{colored(theme, 1, MARK_RULE)}}}
""" if marks else ""        # other charts keep their bytes (STR-055)
    return f"""\
.mc {{ font: 13px {font("body")}; }}
.mc .title {{ font: {theme["font"]["heading_weight"]} 17px {font("heading")}; }}
.mc .grid {{ stroke-width: 1; }}
.mc .front {{ stroke-width: 2; fill: none; }}
.mc .front.open {{ stroke-dasharray: 7 5; }}
.mc .efficient, .mc .dominated, .mc .not-compared, .mc .default {{ stroke-width: 2; }}
.mc .ring {{ stroke-width: 2.5; }}
.mc .fallback {{ stroke-width: 1.5; }}
{colored(theme, 0)}@media (prefers-color-scheme: dark) {{
{colored(theme, 1)}}}
""" + extra


PLOT = {"left": 64, "top": 78, "width": 480, "height": 340, "legend": 590, "total": 1080}
MARKED = {**PLOT, "left": 232, "width": 390, "legend": 650}     # room for earlier models
MARK_NOTE = ("Dotted lines: earlier models at their best measured level, only to compare the "
             "quality; their price is not shown.")


def esc(value):
    return html.escape(str(value), quote=True)


def number(value):
    """At most 4 decimal places, without trailing zeros."""
    text = f"{float(value):.4f}".rstrip("0").rstrip(".")
    return "0" if text == "-0" else text


def short(text, limit):
    return text if len(text) <= limit else text[:limit - 1] + "…"


def label(choice, config):
    """Name and level of a configuration."""
    return f"{choice.by_id[config[0]]['name']} ({config[1]})"


def svg_text(x, y, text, css="", anchor="start", extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}"'
            + (f' class="{css}"' if css else "") + f"{extra}>{esc(text)}</text>")


def svg_open(width, height, title, attrs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" class="mc" role="img" '
            f'aria-label="{esc(title)}" viewBox="0 0 {width} {height}" width="{width}" '
            f'height="{height}"{attrs}>')


def cost_ticks(low, high):
    """Round values for a logarithmic axis; at least two."""
    for steps in ((1, 2, 5), range(1, 10)):
        first, last = math.floor(math.log10(low)), math.ceil(math.log10(high))
        ticks = [s * 10.0 ** e for e in range(first, last + 1) for s in steps]
        ticks = [t for t in ticks if low <= t <= high]
        if len(ticks) >= 2:
            return ticks[::math.ceil(len(ticks) / 9)]
    return [low, high]


def tick_text(value):
    return f"{value:.3g}" if value < 1000 else f"{value:.0f}"


class Scales:
    """Positions of cost and quality in the plot area."""

    def __init__(self, points, marks=()):
        plot = self.plot = MARKED if marks else PLOT
        costs = [max(float(p.cost), 1e-9) for p in points if p.cost > 0]
        self.zero = any(p.cost == 0 for p in points)
        self.left = plot["left"] + (56 if self.zero else 0)
        self.right = plot["left"] + plot["width"]
        self.low, self.high = (min(costs) / 1.4, max(costs) * 1.4) if costs else (0, 0)
        values = [float(p.quality) for p in points] + [float(m[0]) for m in marks]
        self.floor = max(0, math.floor(min(values) / 10) * 10 - 10)
        self.top = min(100, math.ceil(max(values) / 10) * 10 + 10)

    def x(self, cost):
        if cost == 0:
            return self.plot["left"] + 24.0
        share = math.log(max(float(cost), 1e-9) / self.low) / math.log(self.high / self.low)
        return self.left + share * (self.right - self.left)

    def y(self, quality):
        share = (float(quality) - self.floor) / (self.top - self.floor)
        return PLOT["top"] + (1 - share) * PLOT["height"]


def axes(scales, view):
    plot = scales.plot
    bottom, out = plot["top"] + plot["height"], []
    step = 5 if scales.top - scales.floor <= 40 else 10
    for q in range(scales.floor, scales.top + 1, step):
        y = scales.y(q)
        out.append(f'<line class="grid" x1="{plot["left"]}" x2="{scales.right}" '
                   f'y1="{y:.1f}" y2="{y:.1f}"/>')
        out.append(svg_text(plot["left"] - 8, y + 4, q, "soft", "end"))
    if scales.zero:
        out.append(svg_text(plot["left"] + 24, bottom + 20, "0", "soft", "middle"))
        out.append(f'<line class="grid" x1="{scales.left - 8}" x2="{scales.left - 8}" '
                   f'y1="{plot["top"]}" y2="{bottom}"/>')
    for t in cost_ticks(scales.low, scales.high) if scales.high else []:
        out.append(svg_text(scales.x(t), bottom + 20, tick_text(t), "soft", "middle"))
    price = view == PRICE_VIEW
    unit = "Token price" if price else "Cost per accepted task"
    out.append(svg_text((plot["left"] + scales.right) / 2, bottom + 42, unit + ", USD"
                        + (" per million tokens" if price else "") + ", logarithmic",
                        "", "middle"))
    middle = plot["top"] + plot["height"] / 2
    out.append(svg_text(16, middle, "Benchmark quality, 0 to 100" if price
                        else "Accepted tasks, %", "", "middle",
                        f' transform="rotate(-90 16 {middle:.1f})"'))
    return out


def reference_lines(scales, marks):
    """Earlier models: the name left of the quality axis, and a dotted line at the
    height of the quality. Names that would overlap move apart."""
    left, out = scales.plot["left"], []
    if not marks:
        return out
    spots = []
    for quality, _, _ in marks:
        spots.append(max(scales.y(quality), spots[-1] + 16 if spots else 0))
    bottom = scales.plot["top"] + scales.plot["height"]
    for i in range(len(spots) - 1, -1, -1):
        spots[i] = min(spots[i], spots[i + 1] - 16 if i + 1 < len(spots) else bottom)
    out.append(svg_text(left - 42, scales.plot["top"] - 14, "Earlier models", "soft", "end"))
    for (quality, model, level), at in zip(marks, spots):
        y, text = scales.y(quality), f"{model['name']} ({level}): quality {number(quality)}"
        out.append(
            f'<g data-reference="{esc(model["id"])}" data-level="{esc(level)}" '
            f'data-y="{number(quality)}"><title>{esc(text)}</title>'
            f'<path class="mark" d="M{left - 38} {at:.1f}L{left - 28} {y:.1f}"/>'
            f'<path class="mark" d="M{left} {y:.1f}H{scales.right}"/>'
            + svg_text(left - 42, at + 4, f"{short(model['name'], 18)} · "
                       f"{number(round(float(quality), 1))}", "", "end") + "</g>")
    return out


def marker(p, x, y):
    """The mark of a point: its state by shape, its weights by color, and hollow
    when the project cannot use the model."""
    css = f"{p.state} {p.weights}" + ("" if p.usable else " hollow")
    if p.state == "efficient":
        return f'<circle class="{css}" cx="{x:.1f}" cy="{y:.1f}" r="7"/>'
    if p.state == "dominated":
        return (f'<rect class="{css}" x="{x - 5:.1f}" y="{y - 5:.1f}" width="10" '
                'height="10"/>')
    return f'<path class="{css}" d="M{x:.1f} {y - 7:.1f}l7 7l-7 7l-7 -7z"/>'


def place_labels(places):
    """A position for the number of each point that hides neither a mark nor
    another number, if there is one."""
    taken = [(x - 9, y - 9, x + 9, y + 9) for x, y in places]
    spots = [(dx * f, dy * f) for f in (1, 1.6, 2.3) for dx, dy in (
        (0, -21), (21, 0), (-21, 0), (0, 21), (15, -15), (-15, -15), (15, 15), (-15, 15))]
    found = []
    for x, y in places:
        boxes = [(x + dx - 9, y + dy - 7, x + dx + 9, y + dy + 7) for dx, dy in spots]
        box = next((b for b in boxes if not any(
            b[0] < t[2] and t[0] < b[2] and b[1] < t[3] and t[1] < b[3]
            for t in taken)), boxes[0])
        taken.append(box)
        found.append(((box[0] + box[2]) / 2, box[3] - 2))
    return found


def front_line(scales, points, weights):
    """Steps through the efficient points of one kind of weights: what each cost
    buys at least."""
    front = sorted({(p.cost, p.quality) for p in points if p.weights == weights
                    and p.state == "efficient" and p.cost > 0})
    if len(front) < 2:
        return []
    path = f"M{scales.x(front[0][0]):.1f} {scales.y(front[0][1]):.1f}"
    for cost, quality in front[1:]:
        path += f"H{scales.x(cost):.1f}V{scales.y(quality):.1f}"
    return [f'<path class="front {weights}" data-front="{weights}" d="{path}"/>']


def state_text(p):
    """The state of a point in words, for legend, tooltip, and table."""
    return ", ".join([STATES[p.state], WEIGHTS[p.weights]]
                     + ([] if p.usable else ["not usable here"])
                     + (["few results"] if p.few else []))


def point_text(choice, p):
    """Everything known about a point, for the tooltip."""
    used = ", ".join(choice.titles[t] for t in p.routes)
    return (f"{label(choice, p.config)}: quality {number(p.quality)}, USD "
            f"{number(p.cost)}, {state_text(p)}" + (f", used for {used}" if used else ""))


def legend(choice, points, plot):
    x, y, out = plot["legend"], plot["top"], []
    for i, p in enumerate(points, 1):
        out.append(marker(p, x + 34, y - 4))
        out.append(svg_text(x + 18, y, i, "", "end"))
        out.append(svg_text(x + 52, y, short(label(choice, p.config), 58)))
        more = f"{number(p.quality)} at USD {number(p.cost)} · {state_text(p)}"
        out.append(svg_text(x + 52, y + 16, more, "soft"))
        y += 40
        if p.routes:
            out.insert(-3, f'<circle class="ring" cx="{x + 34}" cy="{y - 44:.1f}" r="11"/>')
            names = [choice.titles[t] for t in p.routes]
            for j in range(0, len(names), 2):
                out.append(svg_text(x + 52, y - 8, ("Used for: " if j == 0 else "")
                                    + ", ".join(names[j:j + 2])))
                y += 16
    return out, y


def chart_title(choice, chart):
    what = "all task types together" if chart.task == OVERALL else choice.titles[chart.task]
    ask = ("the most benchmark quality for its token price" if chart.view == PRICE_VIEW
           else "the most accepted tasks for its cost")
    return f"Which model gives {ask}: {what}"


def covered_text(choice, chart):
    return "Covers " + ", ".join(f"{choice.titles[t]} (weight {number(w)})"
                                 for t, w in chart.tasks.items())


def wrap(text, limit):
    lines = [""]
    for word in text.split(" "):
        if lines[-1] and len(lines[-1]) + len(word) >= limit:
            lines.append("")
        lines[-1] += (" " if lines[-1] else "") + word
    return lines


def pareto_svg(choice, chart):
    """One Pareto chart as an svg element."""
    points = sorted(chart.points, key=lambda p: (-p.quality, p.cost, p.config))
    scales, title = Scales(points, chart.marks), chart_title(choice, chart)
    rows, legend_end = legend(choice, points, scales.plot)
    notes = wrap(f"Refreshed {choice.data['refreshed']}. {LINE_NOTE}", 150)
    if chart.task == OVERALL:
        notes += wrap(covered_text(choice, chart), 150)
    if chart.view == PRICE_VIEW:
        notes += [PRICE_NOTE, PLAN_NOTE]
    if chart.marks:
        notes.append(MARK_NOTE)
    end = max(PLOT["top"] + PLOT["height"] + 56, legend_end)
    height = round(end + 18 * len(notes) + 10)
    out = [svg_open(PLOT["total"], height, title, f' data-chart="pareto" data-view="'
                    f'{chart.view}" data-task="{chart.task}"'),
           '<rect class="bg" width="100%" height="100%"/>',
           svg_text(16, 30, title, "title"), *axes(scales, chart.view),
           *reference_lines(scales, chart.marks),
           *front_line(scales, points, "closed"),
           *front_line(scales, points, "open")]
    places = [(scales.x(p.cost), scales.y(p.quality)) for p in points]
    for i, (p, (x, y), at) in enumerate(zip(points, places, place_labels(places)), 1):
        ring = f'<circle class="ring" cx="{x:.1f}" cy="{y:.1f}" r="11"/>' if p.routes else ""
        out.append(
            f'<g data-model="{esc(p.config[0])}" data-level="{esc(p.config[1])}" '
            f'data-x="{number(p.cost)}" data-y="{number(p.quality)}" data-state="{p.state}" '
            f'data-weights="{p.weights}" data-usable="{"yes" if p.usable else "no"}" '
            f'data-routes="{" ".join(p.routes)}"><title>{esc(point_text(choice, p))}</title>'
            f'{ring}{marker(p, x, y)}{svg_text(*at, i, "", "middle")}</g>')
    out += rows
    out += [svg_text(16, end + 18 * (i + 1), n, "soft") for i, n in enumerate(notes)]
    return "\n".join([*out, "</svg>"])


def matrix_roles(choice, task):
    """{model id: (role, level, basis)} of the route of a task type."""
    route, roles = choice.routes.get(task), {}
    if route:
        roles[route["model"]] = [("default", route["level"], route["basis"])]
        if "fallback-model" in route:
            roles.setdefault(route["fallback-model"], []).append(
                ("fallback", route["fallback-level"], route["basis"]))
    return roles


def matrix_models(choice):
    """The columns of the matrix: usable or routed, in the order of the file."""
    routed = {m for t in choice.weights() for m in matrix_roles(choice, t)}
    return [m for m in choice.models if choice.usable(m) or m["id"] in routed]


def is_own(choice, model):
    return bool(choice.own & choice.names(model))


def matrix_svg(choice):
    """Task types against models as an svg element."""
    models, tasks = matrix_models(choice), list(choice.weights())
    left, top, wide, high = 290, 210, 104, 58
    width = max(700, left + wide * len(models) + 110)
    lines = [max([1, *map(len, matrix_roles(choice, t).values())]) for t in tasks]
    height = top + high * sum(lines) + 46
    out = [svg_open(width, height, "Which model does which task"),
           '<rect class="bg" width="100%" height="100%"/>',
           svg_text(16, 30, "Which model does which task", "title"),
           svg_text(16, 52, f"Refreshed {choice.data['refreshed']}. Focus: "
                    f"{choice.data['selection']['focus']}, heaviest task types first.", "soft")]
    for i, m in enumerate(models):
        x, y = left + wide * i + wide / 2, top - 12
        name = short(m["name"], 22) + (" · own" if is_own(choice, m) else "")
        out.append(f"<g><title>{esc(m['name'])}</title>" + svg_text(
            x, y, name, "", "start", f' transform="rotate(-45 {x:.1f} {y})"') + "</g>")
    for j, task in enumerate(tasks):
        y, roles = top + high * sum(lines[:j]), matrix_roles(choice, task)
        out.append(f'<line class="grid" x1="16" x2="{width - 16}" y1="{y}" y2="{y}"/>')
        out.append(svg_text(16, y + high / 2 + 4, choice.titles[task]))
        if not roles:
            out.append(svg_text(left + 8, y + high / 2 + 4, "no recommendation", "soft"))
        for i, m in enumerate(models):
            for k, (role, level, basis) in enumerate(roles.get(m["id"], [])):
                x, at = left + wide * i + 4, y + 4 + high * k
                tip = (f"{choice.titles[task]}: {role} {label(choice, (m['id'], level))}, "
                       f"basis {basis}")
                out.append(
                    f'<g data-task="{task}" data-model="{esc(m["id"])}" data-role="{role}" '
                    f'data-level="{esc(level)}" data-basis="{basis}"><title>{esc(tip)}</title>'
                    f'<rect class="{role}" x="{x + 1}" y="{at + 1}" '
                    f'width="{wide - 10}" height="{high - 10}" rx="4"/>'
                    + cell_text(x + (wide - 8) / 2, at, role, level, basis) + "</g>")
    out.append(svg_text(16, height - 16, "Each cell: role, reasoning level, basis of the "
                        "choice (own results, benchmark, or owner).", "soft"))
    return "\n".join([*out, "</svg>"])


def cell_text(x, y, role, level, basis):
    return "".join(svg_text(x, y + 15 + 15 * i, short(t, 14), "", "middle")
                   for i, t in enumerate((role, level, basis)))


def standalone(svg, mark, theme, marks=False):
    """An svg element as a file: the marker first, then its own style."""
    head, rest = svg.split("\n", 1)
    return f"{head}\n{mark}\n<style>\n{svg_style(theme, marks)}</style>\n{rest}\n"
