# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Quality, cost, and Pareto front of model configurations, calculated exactly."""
from .data import exact

PRICE_VIEW, COST_VIEW, OVERALL = "price", "task-cost", "overall"


class Point:
    """One configuration in one chart."""

    def __init__(self, config, cost, quality):
        self.config, self.cost, self.quality = config, cost, quality
        self.state, self.routes, self.few = "", [], False
        self.usable, self.weights = True, "closed"


def benchmark_quality(choice, config, task):
    """Mean of the scores in all benchmarks of the task type, each on the scale
    0 to 100; None when one is missing (STR-020)."""
    values = []
    for b in choice.benchmarks:
        if task in b["tasks"]:
            score = choice.scores.get((*config, b["id"]))
            if score is None:
                return None
            low, high = exact(b["min"]), exact(b["max"])
            share = (exact(score["value"]) - low) / (high - low)
            values.append(100 * (share if b["better"] == "higher" else 1 - share))
    return sum(values) / len(values) if values else None


def own_results(choice, config, task):
    """(started, accepted, cost) over all results of the task type (STR-022)."""
    rows = [r for r in choice.data.get("result", [])
            if (r["model"], r["level"], r["task"]) == (*config, task)]
    return (sum(r["started"] for r in rows), sum(r["accepted"] for r in rows),
            sum(exact(r["cost"]) for r in rows))


def token_price(choice, model_id):
    price, share = choice.prices.get(model_id), exact(choice.rules["input_share"])
    if price is None:
        return None
    return share * exact(price["input"]) + (1 - share) * exact(price["output"])


def covered_tasks(choice, view):
    """Task types with a weight and at least one quality in the view (STR-023)."""
    def has(config, task):
        if view == PRICE_VIEW:
            return benchmark_quality(choice, config, task) is not None
        return own_results(choice, config, task)[1] > 0
    return {t: w for t, w in choice.weights().items()
            if any(has(c, t) for c in choice.configs)}


def price_point(choice, config, tasks):
    """(point or None, missing data) in the price view."""
    qualities = {t: benchmark_quality(choice, config, t) for t in tasks}
    cost = token_price(choice, config[0])
    missing = [name for name, gap in (("price", cost is None),
                                      ("score", None in qualities.values())) if gap]
    if missing:
        return None, missing
    quality = sum(w * qualities[t] for t, w in tasks.items()) / sum(tasks.values())
    return Point(config, cost, quality), []


def cost_point(choice, config, tasks):
    """(point or None, missing data) in the view of own results."""
    rows = {t: own_results(choice, config, t) for t in tasks}
    if any(n == 0 for n, _, _ in rows.values()) or not any(s for _, s, _ in rows.values()):
        return None, ["result"]
    total = sum(tasks.values())
    cost = sum(w * rows[t][2] / rows[t][0] for t, w in tasks.items()) / total
    rate = sum(w * exact(rows[t][1]) / rows[t][0] for t, w in tasks.items()) / total
    point = Point(config, cost / rate, 100 * rate)
    point.few = any(n < choice.rules["min_results"] for n, _, _ in rows.values())
    return point, []


def set_states(choice, view, points):
    """Mark the efficient points: models with open and with closed weights are
    compared separately, whether the project can use them or not (STR-025 to
    STR-027, STR-057)."""
    best = {}
    for p in points:
        model = choice.by_id[p.config[0]]
        p.usable, p.weights = choice.usable(model), model["weights"]
        best[p.config[0]] = max(p.quality, best.get(p.config[0], p.quality))
    compared = [p for p in points
                if choice.by_id[p.config[0]]["status"] != "retired"
                and (view == COST_VIEW or p.quality == best[p.config[0]])]
    for p in points:
        if p not in compared:
            p.state = "not-compared"
        else:
            p.state = "dominated" if any(
                q.cost <= p.cost and q.quality >= p.quality
                and (q.cost, q.quality) != (p.cost, p.quality)
                for q in compared if q.weights == p.weights) else "efficient"


def reference_marks(choice, view, tasks):
    """(quality, model, level) of each earlier model that has a value for all task
    types of the chart, at its best level; best first."""
    if view != PRICE_VIEW:
        return []
    marks = []
    for model in choice.references:
        found = []
        for level in model["levels"]:
            values = {t: benchmark_quality(choice, (model["id"], level), t) for t in tasks}
            if None not in values.values():
                found.append((sum(w * values[t] for t, w in tasks.items())
                              / sum(tasks.values()), level))
        if found:
            quality = max(q for q, _ in found)
            marks.append((quality, model, next(v for q, v in found if q == quality)))
    return sorted(marks, key=lambda m: -m[0])


class Chart:
    """The points of one view for one task type or overall."""

    def __init__(self, choice, view, task, tasks):
        self.view, self.task, self.tasks = view, task, tasks
        self.points, self.missing = [], []
        for config in choice.configs:
            make = price_point if view == PRICE_VIEW else cost_point
            point, missing = make(choice, config, tasks)
            self.missing += [(what, config) for what in missing]
            if point:
                self.points.append(point)
        self.marks = reference_marks(choice, view, tasks)
        set_states(choice, view, self.points)
        for p in self.points:
            p.routes = [t for t in tasks if t in choice.routes and p.config
                        == (choice.routes[t]["model"], choice.routes[t]["level"])]


def all_charts(choice):
    """Overall charts, then those of each task type, cost view first."""
    covered = {v: covered_tasks(choice, v) for v in (COST_VIEW, PRICE_VIEW)}
    charts = [Chart(choice, v, OVERALL, tasks) for v, tasks in covered.items() if tasks]
    for task in choice.weights():
        charts += [Chart(choice, v, task, {task: tasks[task]})
                   for v, tasks in covered.items() if task in tasks]
    return charts
