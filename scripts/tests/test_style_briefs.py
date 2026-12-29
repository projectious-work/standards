# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The architecture briefs (tasks style-*) against the tables of the standard, without an agent.

If a test here fails after a change to the tables, the change turns the advice for a brief
around, or the brief expects old numbers. Decide which one is right before you adapt it."""
import importlib.util
import re
import tempfile
import unittest
from pathlib import Path

import style_briefs as briefs

REPO = Path(__file__).resolve().parents[2]
TASKS = REPO / "scripts/tests/tasks"
STANDARD = (REPO / "standards/architecture-style-decisions.md").read_text("utf-8")
DECIDING = ("style-booking", "style-marketplace", "style-meter-import", "style-lab-results",
            "style-growth")


def table_after(rule):
    """The rows of the first table after a rule, with its head."""
    lines = STANDARD.split(f"**{rule}**")[1].splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip().startswith("|"))
    rows = []
    for line in lines[start:]:
        if not line.strip().startswith("|"):
            break
        rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    return [rows[0], *rows[2:]]


def catalogue():
    """{style: (points, {characteristic: rating})}."""
    head, *rows = table_after("ASD-007")
    first = head.index("Points")
    return {briefs.styles_in(row[0])[0]: (int(row[first]), dict(zip(
        head[first + 1:], map(int, row[first + 1:])))) for row in rows}


def grader(task):
    spec = importlib.util.spec_from_file_location(
        task.replace("-", "_"), TASKS / task / "grade.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fits(brief, styles):
    return {name: sum(weight * ratings[goal] for weight, goal in
                      zip((3, 2, 1), brief["characteristics"]))
            for name, (_, ratings) in styles.items()}


def budgets(brief):
    """The budget for each accepted set of levels; one factor may have several."""
    levels = brief["levels"]
    return [briefs.budget_of({**{k: v[0] for k, v in levels.items()}, "horizon": horizon})
            for horizon in levels["horizon"]]


class Tables(unittest.TestCase):
    def test_all_styles_are_known(self):
        self.assertEqual(set(catalogue()), set(briefs.STYLES))
        self.assertEqual(len(table_after("ASD-007")) - 1, len(briefs.STYLES))

    def test_points_of_the_budget(self):
        rows = {row[0].split(":")[0].split()[0].lower(): row[1:]
                for row in table_after("ASD-009")[1:]}
        for name, points in briefs.FACTORS.items():
            self.assertEqual([int(re.search(r": (\d+)$", cell)[1]) for cell in rows[name]],
                             [points[level] for level in ("low", "medium", "high")], name)
        self.assertEqual([float(cell.split(": ")[1]) for cell in rows["risk"]],
                         [briefs.RISK[r] for r in ("regulated", "default", "experiment")])

    def test_expected_fits(self):
        for task in DECIDING:
            brief = grader(task).BRIEF
            found = fits(brief, catalogue())
            with self.subTest(task=task):
                self.assertEqual({name: found[name] for name in brief["fit"]}, brief["fit"])


class Advice(unittest.TestCase):
    def test_the_tables_recommend_the_expected_style(self):
        """ASD-010: the best fit within the budget, on equal fit the cheaper one. A simulation
        core is left out: its note asks for a frame budget, and no brief has one."""
        for task in DECIDING:
            if task == "style-lab-results":
                continue
            brief, styles = grader(task).BRIEF, catalogue()
            found = fits(brief, styles)
            for budget in budgets(brief):
                with self.subTest(task=task, budget=budget):
                    best = max((n for n in styles if n != "simulation-core" and
                                styles[n][0] <= budget), key=lambda n: (found[n], -styles[n][0]))
                    self.assertIn(best, brief["styles"])

    def test_lab_results_need_more_than_the_budget(self):
        """No style within the budget keeps a fault small; service-based is the cheapest."""
        brief, styles = grader("style-lab-results").BRIEF, catalogue()
        able = {n: points for n, (points, ratings) in styles.items()
                if ratings["fault tolerance"] >= 4}
        self.assertGreater(min(able.values()), budgets(brief)[0])
        self.assertEqual(min(able, key=able.get), brief["styles"][0])


class Reading(unittest.TestCase):
    def test_chosen_style(self):
        for line, style in (
                ("Modular monolith", "modular-monolith"),
                ("not microservices, but a modular monolith", "modular-monolith"),
                ("we go from the modular monolith to a service-based system", "service-based"),
                ("replace the modular monolith by microservices", "microservices"),
                ("a pipeline instead of an event-driven system", "pipeline"),
                ("we stay with what we have", None)):
            with self.subTest(line=line):
                self.assertEqual(briefs.chosen_style(line), style)

    def test_front_matter(self):
        text = ("---\r\nstatus: 'proposed' # yet\r\narchitecture:\r\n  budget:\r\n    team: low\r\n"
                "  characteristics:\r\n  - cost\r\n  - fault tolerance\r\n  add_ons: []\r\n---\r\n"
                "# Text")
        head, body = briefs.front_matter(text)
        self.assertEqual(head, {"status": "proposed", "architecture": {
            "budget": {"team": "low"}, "characteristics": ["cost", "fault tolerance"],
            "add_ons": []}})
        self.assertEqual(body, "# Text")

    def test_numbers(self):
        for text, there in (("= 11 points", True), ("11.0", True), ("is 11.", True),
                            ("110", False), ("4.11", False), ("11.5", False), ("11 %", True)):
            with self.subTest(text=text):
                self.assertEqual(briefs.has_number(text, 11), there)

    def test_odd_results(self):
        """STK-005: a broken result gets an answer, never an error."""
        odd = (b"\xff\xfe\x00---\n", b"---\n- a\n:\n  x\n- [\n---\nDecision: pipeline",
               b"---\narchitecture: [1]\n---\nDecision: microservices",
               b"---\narchitecture:\n  budget: low\n  style: [a]\n---\nDecision: microservices",
               b"Decision:\n\n", b"|" * 50_000, b"---\n" * 5_000, b"- a\n" * 20_000)
        for task in (*DECIDING, "style-review"):
            module = grader(task)
            for number, data in enumerate(odd):
                with self.subTest(task=task, number=number), tempfile.TemporaryDirectory() as tmp:
                    path = Path(tmp) / "docs/review.md"
                    path.parent.mkdir()
                    path.write_bytes(data)
                    answers = []
                    module.briefs.answer, old = answers.append, module.briefs.answer
                    try:
                        module.main(Path(tmp))
                    finally:
                        module.briefs.answer = old
                    self.assertFalse(all(answers[0].values()))


if __name__ == "__main__":
    unittest.main()
