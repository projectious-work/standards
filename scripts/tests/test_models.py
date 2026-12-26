# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Tests of models.toml and model-charts (feature specification
standards-model-routing@v5), in a temporary repository."""
import base64, contextlib, datetime, hashlib, html.parser, io, re, shutil, sys, tempfile
import tomllib, unittest
import xml.etree.ElementTree
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import REPO, standards

BUNDLE = REPO / "standards"
SPEC = tomllib.loads((REPO / "docs/specs/standards-model-routing/v5/interfaces.toml").read_text())
FILE_FORMAT, DATA_FORMAT = SPEC["format"]
EXAMPLE = FILE_FORMAT["example"]
SETTINGS = "schema = 1\n[agents]\n" + "\n".join(
    p.removeprefix("agents.") for p in FILE_FORMAT["example_settings"].split("; "))
TODAY = datetime.date(2026, 12, 22)
RESULT = ('[[result]]\nmodel = "{}"\nlevel = "{}"\ntask = "{}"\nstarted = {}\n'
          'accepted = {}\ncost = {}\nsource = "a.md"\ndate = "2026-12-20"\n')
FILES = ["docs/models/index.html", "docs/models/pareto.svg", "docs/models/matrix.svg"]
SMALL, LARGE = "alpha-small-2", "alpha-large-2"
MARK_TEXT = next(t for t in SPEC["text"] if t["id"] == "text.marks")


def earlier(ident, name, scores, benchmark="code-bench"):
    """The records of an earlier model with {level: score}."""
    levels = ", ".join(f'"{v}"' for v in scores)
    return (f'[[model]]\nid = "{ident}"\nname = "{name}"\nprovider = "Alpha"\n'
            f'family = "Alpha Large"\nlevels = [{levels}]\nstatus = "active"\n'
            'weights = "closed"\nsource = "a.md"\nchecked = "2026-12-22"\nreference = true\n'
            + "".join(f'[[score]]\nmodel = "{ident}"\nlevel = "{v}"\nbenchmark = '
                      f'"{benchmark}"\nvalue = {n}\nsource = "a.md"\nchecked = "2026-12-22"\n'
                      for v, n in scores.items()))


OLD = earlier("alpha-large-1", "Alpha Large 1", {"low": 41, "high": 52.34})


class Elements(html.parser.HTMLParser):
    """Every element with its attributes and, for charts, the chart it is in."""

    def __init__(self, text):
        super().__init__()
        self.found, self.chart = [], None
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("data-chart"):
            self.chart = (attrs["data-view"], attrs["data-task"])
        self.found.append((tag, attrs, self.chart))

    def points(self, view, task):
        return {(a["data-model"], a["data-level"]): a for t, a, c in self.found
                if t == "g" and "data-x" in a and c == (view, task)}

    def values(self, view, task):
        return {k: (a["data-x"], a["data-y"], a["data-state"])
                for k, a in self.points(view, task).items()}

    def missing(self, view, task):
        return {(a["data-missing"], a["data-model"], a["data-level"])
                for _, a, c in self.found if "data-missing" in a and c == (view, task)}

    def charts(self):
        return [(a["data-view"], a["data-task"]) for _, a, _ in self.found
                if "data-chart" in a]


class ModelCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo, self.bundle = Path(tmp.name) / "repo", BUNDLE
        self.repo.mkdir()
        self.file = self.repo / "models.toml"
        (self.repo / "standards.toml").write_text(SETTINGS)

    def text(self, *pairs, extra=""):
        text = EXAMPLE
        for old, new in pairs:
            self.assertIn(old, text)
            text = text.replace(old, new, 1)
        return text + extra

    def check(self, *pairs, extra="", today=TODAY):
        self.file.write_text(self.text(*pairs, extra=extra))
        return self.run_check(today)

    def run_check(self, today=TODAY):
        problems, warnings = [], []
        standards.check_models(self.repo, self.bundle, problems, warnings, today)
        return problems, warnings

    def message(self, ident, rule="", **values):
        text = next(m["text"] for m in SPEC["message"] if m["id"] == ident)
        for k, v in {"rule": rule, **values}.items():
            text = text.replace(f"<{k.replace('_', ' ')}>", str(v))
        return "models.toml: " + text

    def charts(self, *pairs, extra="", args=False):
        """(exit code, output, elements of the page) of model-charts."""
        if pairs or extra or not self.file.exists():
            self.file.write_text(self.text(*pairs, extra=extra))
        out, code = io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            try:
                standards.cmd_model_charts(self.repo, self.bundle, args)
            except SystemExit as e:
                code = e.code
        page = self.repo / FILES[0]
        return code, out.getvalue(), Elements(page.read_text()) if page.is_file() else None

    def drawn(self, *pairs, extra=""):
        code, out, page = self.charts(*pairs, extra=extra)
        self.assertEqual(code, 0, out)
        return page


class ModelFileTest(ModelCase):
    def test_m1_quiet(self):
        self.assertEqual(self.run_check(), ([], []))
        self.assertEqual(self.check(), ([], []))

    def test_m1_not_a_file(self):
        self.file.mkdir()
        self.assertEqual(self.run_check(), ([self.message("file.not-file", "MRT-001")], []))
        self.file.rmdir()
        outside = self.repo.parent / "secret.toml"
        outside.write_text("secret [")
        self.file.symlink_to(outside)
        self.assertEqual(self.run_check(), ([self.message("file.outside", "MRT-001")], []))
        self.file.unlink()
        self.file.write_text("#" * 1_000_001)
        self.assertEqual(self.run_check(), ([self.message("file.size", "MRT-001")], []))
        self.file.write_text("[" + "#" * 999_999)
        self.assertIn("not valid TOML", self.run_check()[0][0])

    def test_m1_syntax(self):
        for raw in (b"broken [", b"\xff\xfe", b"a = " + b"[" * 100_000):
            self.file.write_bytes(raw)
            problems, warnings = self.run_check()
            self.assertEqual((len(problems), warnings), (1, []))
            self.assertRegex(problems[0], r"^models\.toml: not valid TOML \(.+\); fix: "
                             r"correct the syntax \(MRT-001\)$")

    def test_m1_schema(self):
        source = 'source = "https://example.com/alpha/models"'
        for old, new, part in (
                ('focus = "software"', "focus = 3", "selection.focus"),
                ("schema = 1", "schema = 1\ncolour = 1", "colour"),
                (source, 'source = "http://example.com"', "model[0].source"),
                (source, 'source = "../secret"', "model[0].source"),
                (source, 'source = "/etc/passwd"', "model[0].source"),
                (source, 'source = "javascript:alert(1)"', "model[0].source"),
                (source, 'source = "https://a b"', "model[0].source"),
                ('"Alpha Large 2"', r'"a\u001b[2Jb"', "model[0].name"),
                ("input = 5", "input = -1", "price[0].input"),
                ("input = 5", "input = true", "price[0].input"),
                ("schema = 1", "schema = 1\nmax-age-days = 0", "max-age-days"),
                ('"2026-12-22"\n\n[selection]', '"2026-13-22"\n\n[selection]', "refreshed")):
            with self.subTest(new=new):
                problems, warnings = self.check((old, new))
                self.assertEqual((len(problems), warnings), (1, []), problems)
                self.assertRegex(problems[0], r"(?s)^models\.toml: .*; fix: .* \(MRT-001\)$")
                self.assertIn(part, problems[0])
                self.assertNotIn("\x1b", problems[0])

    def test_m1_numbers(self):
        for old, new, path in (("value = 80", "value = nan", "score[0].value"),
                               ("input = 5", "input = inf", "price[0].input")):
            self.assertEqual(self.check((old, new)), (
                [self.message("file.number", "MRT-005", key_path=path)], []))

    def test_m1_bundle_without_data(self):
        self.bundle = self.repo.parent / "bundle"
        self.bundle.mkdir()
        self.file.write_text("broken [")
        self.assertEqual(self.run_check(), ([], []))


class ContradictionTest(ModelCase):
    def one(self, ident, *pairs, extra="", rule="MRT-005", **values):
        self.assertEqual(self.check(*pairs, extra=extra),
                         ([self.message(ident, rule, **values)], []))

    def unknown(self, path, what, value):
        return self.message("record.unknown", "MRT-005", key_path=path, value=value).replace(
            "<focus|task type|model|benchmark>", what)

    def test_m2_1_unknown(self):
        score = 'model = "beta-mini"\nlevel = "default"'
        for pair, want in (
                (('"software"', '"games"'), ("selection.focus", "focus", "games")),
                (("[[access]]", "[selection.weights]\ncooking = 2\n[[access]]"),
                 ("selection.weights.cooking", "task type", "cooking")),
                ((score, score.replace("beta", "delta")), ("score[3].model", "model",
                                                           "delta-mini")),
                (('"code-bench"\nvalue = 60', '"x-bench"\nvalue = 60'),
                 ("score[3].benchmark", "benchmark", "x-bench")),
                (('"coding", "debugging"', '"coding", "debugging", "cooking"'),
                 ("benchmark[0].tasks", "task type", "cooking"))):
            self.assertEqual(self.check(pair), ([self.unknown(*want)], []))

    def test_m2_2_records(self):
        extra = ('[[score]]\nmodel = "alpha-small-2"\nlevel = "high"\nbenchmark = "code-bench"\n'
                 'value = 1\nsource = "a.md"\nchecked = "2026-12-22"\n')
        self.one("record.level", extra=extra, key_path="score[4].level", model=SMALL,
                 level="high", levels="medium")
        price = EXAMPLE[EXAMPLE.index("[[price]]"):EXAMPLE.rindex("[[price]]")]
        self.one("record.twice", extra=price + price, table="price", key=LARGE)
        self.one("record.range", ("value = 80", "value = 101"), key_path="score[0].value",
                 value=101, min=0, max=100)
        self.one("record.scale", ("min = 0", "min = 100"), id="code-bench")
        self.one("record.count", ("accepted = 18", "accepted = 21"),
                 key_path="result[0].accepted")

    def test_m2_3_excluded(self):
        self.one("record.excluded", ('"Gamma"', '" beta MINI "'), rule="MRT-003",
                 id="beta-mini", match=" beta MINI ")

    def test_m2_4_5_declared(self):
        self.one("access.undeclared", ('"Alpha API"', '"Other API"'), name="Coding agent",
                 service="Other API")
        (self.repo / "standards.toml").write_text(SETTINGS.replace(SMALL, "other"))
        self.assertEqual(self.check(), ([self.message(
            "route.undeclared", task=t, model=SMALL) for t in ("coding", "debugging")], []))

    def test_m2_6_usable(self):
        access = EXAMPLE[EXAMPLE.index("[[access]]"):EXAMPLE.rindex("[[access]]")]
        self.assertEqual(self.check((access, "")), ([
            self.message("route.not-usable", "MRT-004", task=t, model=m)
            for t in ("coding", "debugging") for m in (SMALL, LARGE)], []))
        at = EXAMPLE.index('id = "alpha-small-2"')
        self.file.write_text(EXAMPLE[:at] + EXAMPLE[at:].replace('"active"', '"retired"', 1))
        self.assertEqual(self.run_check(), ([
            self.message("route.retired", "MRT-012", task=t, model=SMALL)
            for t in ("coding", "debugging")], []))

    def no_evidence(self, task, basis, model, level):
        return self.message("route.no-evidence", "MRT-012", task=task, model=model,
                            level=level).replace("<own|benchmark>", basis)

    def test_m2_7_8_evidence(self):
        few = ("started = 20\naccepted = 17", "started = 9\naccepted = 9")
        self.assertEqual(self.check(few), (
            [self.no_evidence("coding", "own", SMALL, "medium")], []))
        self.assertEqual(self.check(few, extra=RESULT.format(
            SMALL, "medium", "coding", 9, 9, 1)), ([], []))
        score = EXAMPLE[EXAMPLE.index('[[score]]\nmodel = "alpha-large-2"\nlevel = "medium"'):
                        EXAMPLE.index('[[score]]\nmodel = "alpha-small-2"')]
        route = ('task = "debugging"\nmodel = "alpha-small-2"',
                 'task = "debugging"\nmodel = "alpha-large-2"')
        self.assertEqual(self.check((score, ""), route), (
            [self.no_evidence("debugging", "benchmark", LARGE, "medium")], []))
        self.assertEqual(self.check((score, ""), route, (
            'basis = "benchmark"', 'basis = "owner"')), ([], []))

    def test_m2_9_fallback(self):
        both = 'fallback-model = "alpha-large-2"\nfallback-level = "high"'
        for new in ('fallback-level = "high"', 'fallback-model = "alpha-large-2"',
                    'fallback-model = "alpha-small-2"\nfallback-level = "medium"'):
            problems, _ = self.check((both, new))
            self.assertEqual(len(problems), 1, problems)
            self.assertRegex(problems[0], r"^models\.toml: route coding: .*; fix: name "
                             r"another model or level with both fallback keys, or neither "
                             r"\(MRT-012\)$")

    def test_m2_10_order(self):
        problems, warnings = self.check(('"software"', '"games"'), ('"Alpha API"', '"Other"'),
                                        ("value = 80", "value = 101"),
                                        today=datetime.date(2027, 6, 1))
        self.assertEqual([p.split()[1] for p in problems],
                         ["selection.focus:", "access", "score[0].value:"])
        self.assertEqual(len(warnings), 1)      # an error hides no reminder

    def test_m2_wrong_settings_do_not_stop_the_check(self):
        for text in ("broken [", "agents = 3", "[agents]\nmodels = 3\nai_services = 4"):
            (self.repo / "standards.toml").write_text(text)
            self.assertEqual(self.check(), ([], []))


class ReminderTest(ModelCase):
    def test_m3_1_never(self):
        self.file.write_text('schema = 1\n[selection]\nfocus = "research"\n')
        self.assertEqual(self.run_check(), ([], [self.message("refresh.never", "MRT-015")]))

    def test_m3_2_3_age(self):
        day = datetime.date
        self.assertEqual(self.check(today=day(2027, 1, 21)), ([], []))
        self.assertEqual(self.check(today=day(2027, 1, 22)), (
            [], [self.message("refresh.old", "MRT-015", n=31, limit=30)]))
        self.assertEqual(self.check(("schema = 1", "schema = 1\nmax-age-days = 60"),
                                    today=day(2027, 1, 22)), ([], []))
        self.assertEqual(self.check(today=day(2026, 12, 21)), (
            [], [self.message("refresh.future", "MRT-015")]))

    def test_m3_4_5(self):
        at = EXAMPLE.index('id = "alpha-small-2"')
        self.file.write_text(EXAMPLE[:at] + EXAMPLE[at:].replace(
            '"active"', '"retiring"\nretires = "2027-03-01"', 1))
        self.assertEqual(self.run_check(), ([], [self.message(
            "route.retiring", "MRT-015", task=t, model=SMALL, date="2027-03-01")
            for t in ("coding", "debugging")]))
        last = EXAMPLE[EXAMPLE.rindex("[[route]]"):]
        self.assertEqual(self.check(('["Beta Mini"]', '["Beta Mini", "Delta", "gamma "]'),
                                    (last, "")), (
            [], [self.message("add.no-data", "MRT-007", selector="Delta")]))


class ChartTest(ModelCase):
    def test_m4_1_files(self):
        code, out, _ = self.charts()
        self.assertEqual((code, out), (0, "".join(f"write: {f}\n" for f in FILES)))
        first = {f: (self.repo / f).read_bytes() for f in FILES}
        self.assertEqual(self.charts()[:2], (0, ""))
        self.assertEqual(self.charts(args=True)[:2], (0, ""))
        self.assertEqual(sorted(p.relative_to(self.repo).as_posix() for p in
                                (self.repo / "docs").rglob("*.*")), sorted(FILES))
        self.assertEqual(self.run_check(), ([], []))
        for f in FILES:
            (self.repo / f).unlink()
        self.charts()
        self.assertEqual(first, {f: (self.repo / f).read_bytes() for f in FILES})

    def test_m4_2_to_5_values(self):
        page = self.drawn()
        price = {(LARGE, "high"): ("9", "80", "efficient"),
                 (SMALL, "medium"): ("1.8", "73", "efficient"),
                 (LARGE, "medium"): ("9", "74", "not-compared")}
        cost = {(LARGE, "high"): ("0.8", "90", "efficient"),
                (SMALL, "medium"): ("0.4", "85", "efficient")}
        for task in ("coding", "overall"):
            self.assertEqual(page.values("price", task), price)
            self.assertEqual(page.values("task-cost", task), cost)
            self.assertEqual(page.missing("price", task), {("price", "beta-mini", "default")})
            self.assertEqual(page.missing("task-cost", task), {
                ("result", LARGE, "medium"), ("result", "beta-mini", "default")})
        self.assertEqual(page.charts(), [
            ("task-cost", "overall"), ("price", "overall"), ("task-cost", "coding"),
            ("price", "coding"), ("price", "debugging")])
        self.assertEqual(page.points("price", "overall")[SMALL, "medium"]["data-routes"],
                         "coding debugging")

    def test_m4_6_dominated_and_not_usable(self):
        own = ('[[price]]\nmodel = "beta-mini"\ninput = 1.8\noutput = 1.8\nbasis = "own"\n'
               'source = "a.md"\nchecked = "2026-12-22"\n')
        beta = ("beta-mini", "default")
        self.assertEqual(self.drawn(extra=own).values("price", "coding")[beta],
                         ("1.8", "60", "efficient"))
        closed = ('weights = "open"', 'weights = "closed"')
        self.assertEqual(self.drawn(closed, extra=own).values("price", "coding")[beta],
                         ("1.8", "60", "dominated"))
        access = EXAMPLE[EXAMPLE.rindex("[[access]]"):EXAMPLE.index("[[exclude]]")]
        page = self.drawn((access, ""), extra=own)
        self.assertEqual(page.values("price", "coding")[beta], ("1.8", "60", "efficient"))
        point = page.points("price", "coding")[beta]
        self.assertEqual((point["data-weights"], point["data-usable"]), ("open", "no"))
        point = page.points("price", "coding")[LARGE, "high"]
        self.assertEqual((point["data-weights"], point["data-usable"]), ("closed", "yes"))
        self.assertIn("efficient, open weights, not usable here",
                      (self.repo / FILES[0]).read_text())

    def test_m4_11_two_fronts(self):
        """STR-057, STR-058: closed and open weights have a line each."""
        price = ('[[price]]\nmodel = "{}"\ninput = {}\noutput = {}\nbasis = "own"\n'
                 'source = "a.md"\nchecked = "2026-12-22"\n')
        model = EXAMPLE[EXAMPLE.index('[[model]]\nid = "beta-mini"'):EXAMPLE.index("[[price]]")]
        score = EXAMPLE[EXAMPLE.index('[[score]]\nmodel = "beta-mini"'):
                        EXAMPLE.index("[[result]]")]
        new = lambda t: t.replace("beta-mini", "beta-large").replace("Beta Mini", "Beta Large")
        extra = (price.format("beta-mini", 1.8, 1.8) + price.format("beta-large", 5, 5)
                 + new(model) + new(score).replace("value = 60", "value = 70"))
        page = self.drawn(extra=extra)
        lines = [a["data-front"] for _, a, c in page.found
                 if "data-front" in a and c == ("price", "coding")]
        self.assertEqual(lines, ["closed", "open"])
        states = {k[0]: v[2] for k, v in page.values("price", "coding").items()
                  if k[0].startswith("beta")}
        self.assertEqual(states, {"beta-mini": "efficient", "beta-large": "efficient"})
        self.assertEqual(self.run_check(), ([], []))
        self.assertIn(".front.open { stroke-dasharray", (self.repo / FILES[1]).read_text())

    def test_m4_12_retired_models_are_not_compared(self):
        at = EXAMPLE.index('id = "alpha-small-2"')
        text = EXAMPLE[:at] + EXAMPLE[at:].replace('"active"', '"retired"', 1)
        self.file.write_text(text[:text.index("[[route]]")])
        code, out, page = self.charts()
        self.assertEqual(code, 0, out)
        self.assertEqual(page.values("price", "coding")[SMALL, "medium"][2], "not-compared")

    def test_m4_7_overall(self):
        page = self.drawn(extra=RESULT.format(LARGE, "high", "debugging", 10, 10, 20)
                          + RESULT.format(SMALL, "medium", "debugging", 10, 5, 10))
        self.assertEqual(page.values("task-cost", "overall"), {
            (LARGE, "high"): ("1.4316", "95", "efficient"),
            (SMALL, "medium"): ("0.9926", "67.5", "efficient")})

    def test_m4_8_nothing_accepted(self):
        page = self.drawn(extra=RESULT.format("beta-mini", "default", "coding", 12, 0, 3))
        self.assertIn(("result", "beta-mini", "default"), page.missing("task-cost", "coding"))

    def test_m4_9_scale_and_mean(self):
        bench = ('[[benchmark]]\nid = "b2"\nname = "B2"\nversion = "1"\ntasks = ["{}"]\n'
                 'min = 0\nmax = 50\nbetter = "lower"\nsource = "a.md"\n[[score]]\n'
                 'model = "alpha-large-2"\nlevel = "high"\nbenchmark = "b2"\nvalue = 10\n'
                 'source = "a.md"\nchecked = "2026-12-22"\n')
        page = self.drawn(extra=bench.format("review"))
        self.assertEqual(page.values("price", "review"),
                         {(LARGE, "high"): ("9", "80", "efficient")})
        page = self.drawn(extra=bench.format("coding"))
        self.assertEqual(set(page.points("price", "coding")), {(LARGE, "high")})
        self.assertIn(("score", SMALL, "medium"), page.missing("price", "coding"))

    def test_m4_10_exact_and_independent_of_order(self):
        parts = re.split(r"(?m)^(?=\[)", EXAMPLE)
        head, tables = parts[0] + parts[1], parts[2:]
        self.file.write_text(head + "".join(reversed(tables)))
        code, _, page = self.charts()
        self.assertEqual(code, 0)
        self.assertEqual(page.values("price", "coding"),
                         self.drawn().values("price", "coding"))
        page = self.drawn(("value = 74", "value = 80.00001"))
        self.assertEqual(page.values("price", "coding")[LARGE, "medium"],
                         ("9", "80", "efficient"))
        self.assertEqual(page.values("price", "coding")[LARGE, "high"],
                         ("9", "80", "not-compared"))

    def test_m4_13_few_results(self):
        page = self.drawn(('basis = "own"', 'basis = "benchmark"'),
                          ("started = 20\naccepted = 17", "started = 8\naccepted = 7"))
        text = (self.repo / FILES[0]).read_text()
        self.assertEqual(text.count("dominated, closed weights, few results"), 6)
        # table, legend, and tooltip of 2 charts
        self.assertEqual(page.values("task-cost", "coding")[SMALL, "medium"][1], "87.5")

    def test_equal_points_share_their_state(self):
        page = self.drawn(("value = 74", "value = 80"))
        states = {k: v[2] for k, v in page.values("price", "coding").items()}
        self.assertEqual(states[LARGE, "medium"], "efficient")
        self.assertEqual(states[LARGE, "high"], "efficient")

    def test_smallest_and_largest_amounts_can_be_drawn(self):
        self.drawn(("input = 1\noutput = 5", "input = 5e-324\noutput = 5e-324"),
                   ("input = 5\n", "input = 1e15\n"))

    def test_cost_zero_has_its_own_strip(self):
        self.drawn(("input = 1\noutput = 5", "input = 0\noutput = 0"))
        self.assertIn('text-anchor="middle" class="soft">0</text>',
                      (self.repo / FILES[0]).read_text())


class EarlierModelTest(ModelCase):
    def marks(self, page, chart):
        return {a["data-reference"]: (a["data-level"], a["data-y"])
                for t, a, c in page.found if "data-reference" in a and c == chart}

    def svg(self, task="coding"):
        """The price chart of a task type as an element tree."""
        text = (self.repo / FILES[0]).read_text()
        found = re.search(rf'<svg[^>]*data-view="price" data-task="{task}".*?</svg>', text, re.S)
        return xml.etree.ElementTree.fromstring(found[0])

    def spots(self):
        """[(name, y of the name, y of the line)] of the marks, from top to bottom."""
        ns, out = "{http://www.w3.org/2000/svg}", []
        for g in self.svg().iter(ns + "g"):
            if g.get("data-reference"):
                text, paths = g.find(ns + "text"), g.findall(ns + "path")
                line = float(re.fullmatch(r"M[\d.]+ ([\d.]+)H[\d.]+", paths[1].get("d"))[1])
                out.append((text.text, float(text.get("y")), line))
        return out

    def test_m2_11_never_routed(self):
        flag = ('id = "alpha-small-2"', 'id = "alpha-small-2"\nreference = true')
        name = {"model": SMALL, "rule": "MRT-023"}
        expected = [self.message("route.reference", task=t, **name)
                    for t in ("coding", "debugging")]
        self.assertEqual(self.check(flag)[0], expected)
        retired = ('levels = ["medium"]\nstatus = "active"',
                   'levels = ["medium"]\nstatus = "retired"')
        self.assertEqual(self.check(flag, retired)[0], [
            self.message("route.retired", "MRT-012", task=t, model=SMALL)
            for t in ("coding", "debugging")])
        found = self.check(('id = "alpha-small-2"', 'id = "alpha-small-2"\nreference = "yes"'))[0]
        self.assertEqual(len(found), 1)
        self.assertIn("reference", found[0])

    def test_m4_14_marks(self):
        before = self.drawn()
        page = self.drawn(extra=OLD)
        for task in ("coding", "debugging", "overall"):
            self.assertEqual(self.marks(page, ("price", task)),
                             {"alpha-large-1": ("high", "52.34")})
        self.assertEqual(self.marks(page, ("task-cost", "coding")), {})
        self.assertEqual(page.charts(), before.charts())
        for chart in before.charts():
            self.assertEqual(page.values(*chart), before.values(*chart))
            self.assertEqual(page.missing(*chart), before.missing(*chart))
        self.assertEqual([s[0] for s in self.spots()], ["Alpha Large 1 · 52.3"])
        matrix = (self.repo / FILES[2]).read_text()
        self.assertNotIn("Alpha Large 1", matrix)
        text = html.unescape((self.repo / FILES[0]).read_text())
        for part in (MARK_TEXT["text"], MARK_TEXT["heading"], MARK_TEXT["usable"]):
            self.assertIn(part, text)

    def test_equal_levels_take_the_first(self):
        page = self.drawn(extra=earlier("x", "X", {"low": 50, "high": 50}))
        self.assertEqual(self.marks(page, ("price", "coding")), {"x": ("low", "50")})

    def test_m4_15_names_do_not_overlap(self):
        for low in (0, 50, 97.5):
            with self.subTest(low=low):
                self.drawn(extra="".join(earlier(f"x{i}", f"X {i}", {"a": low + i / 2})
                                         for i in range(6)))
                spots = self.spots()
                self.assertEqual(len(spots), 6)
                self.assertEqual(len({s[2] for s in spots}), 6)
                gaps = [b[1] - a[1] for a, b in zip(spots, spots[1:])]
                self.assertGreaterEqual(min(gaps), 15.9)
                self.assertGreaterEqual(spots[0][1], standards.PLOT["top"])
                self.assertLessEqual(spots[-1][1],
                                     standards.PLOT["top"] + standards.PLOT["height"] + 5)

    def test_m4_16_without_a_score(self):
        search = ('[[benchmark]]\nid = "b2"\nname = "B2"\nversion = "1"\ntasks = ["{}"]\n'
                  'min = 0\nmax = 100\nbetter = "higher"\nsource = "a.md"\n')
        page = self.drawn(extra=search.format("research")
                          + earlier("x", "X <1>", {"a": 50}, "b2"))
        self.assertNotIn(("price", "research"), page.charts())
        absent = MARK_TEXT["absent"].split("<")[0]
        self.assertIn(absent + "X &lt;1&gt;.", (self.repo / FILES[0]).read_text())
        scores = "".join(f'[[score]]\nmodel = "{m}"\nlevel = "{v}"\nbenchmark = "b2"\n'
                         'value = 70\nsource = "a.md"\nchecked = "2026-12-22"\n'
                         for m, v in ((LARGE, "high"), (SMALL, "medium")))
        page = self.drawn(extra=search.format("coding") + OLD + scores)
        self.assertEqual(self.marks(page, ("price", "coding")), {})
        self.assertEqual(self.marks(page, ("price", "overall")), {})
        self.assertIn("alpha-large-1", self.marks(page, ("price", "debugging")))
        self.assertIn(absent + "Alpha Large 1.", (self.repo / FILES[0]).read_text())

    def test_m5_13_other_charts_keep_their_bytes(self):
        self.drawn()
        self.assertFalse(any(".mark" in (self.repo / f).read_text() for f in FILES))
        plain = standards.svg_style(standards.load_theme(self.repo, self.bundle, []))
        self.drawn(extra=OLD)
        page = (self.repo / FILES[0]).read_text()
        self.assertNotIn("<script", page)
        style = re.search(r'<style id="layout">(.*?)</style>', page, re.S)[1]
        self.assertTrue(style.startswith(standards.PAGE_STYLE + plain))
        digest = base64.b64encode(hashlib.sha256(style.encode()).digest()).decode()
        self.assertIn(f"'sha256-{digest}'", page)


class PageTest(ModelCase):
    def rows(self, name=FILES[2]):
        """{task title: cells} of the matrix, in order, read from the SVG."""
        root = xml.etree.ElementTree.parse(self.repo / name).getroot()
        return [t.text for t in root if t.get("x") == "16.0"][2:-1]

    def cells(self):
        text = (self.repo / FILES[2]).read_text()
        return [tuple(a[f"data-{k}"] for k in ("task", "model", "role", "level", "basis"))
                for _, a, _ in Elements(text).found if "data-role" in a]

    def test_m5_1_matrix(self):
        self.drawn()
        tasks = DATA_FORMAT["task_types"]
        titles = [t["title"] for t in tasks.values()]
        self.assertEqual(self.rows(), titles)
        self.assertEqual(list(tasks)[:5], ["planning", "coding", "debugging", "review",
                                           "front-end"])
        self.assertEqual(sorted(self.cells())[:2], [
            ("coding", LARGE, "fallback", "high", "own"),
            ("coding", SMALL, "default", "medium", "own")])
        text = (self.repo / FILES[2]).read_text()
        self.assertEqual(text.count("no recommendation"), 10)
        self.assertIn("Beta Mini · own", text)

    def test_m5_2_weights(self):
        self.drawn(("[[access]]", "[selection.weights]\nphysics = 5\noffice = 0\n[[access]]"))
        rows = self.rows()
        self.assertEqual((rows[0], len(rows)), ("Physics and simulation", 11))
        self.assertNotIn("Presentations and office documents", rows)

    def test_one_model_as_default_and_fallback(self):
        self.drawn(('fallback-model = "alpha-large-2"\nfallback-level = "high"\nbasis = "own"',
                    'basis = "own"'),
                   ('model = "alpha-small-2"\nlevel = "medium"\nfallback-model = '
                    '"alpha-large-2"\nfallback-level = "high"\nbasis = "benchmark"',
                    'model = "alpha-large-2"\nlevel = "medium"\nfallback-model = '
                    '"alpha-large-2"\nfallback-level = "high"\nbasis = "benchmark"'))
        self.assertEqual([c[2:] for c in self.cells() if c[0] == "debugging"], [
            ("default", "medium", "benchmark"), ("fallback", "high", "benchmark")])

    def test_m5_3_page(self):
        page = self.drawn()
        text = (self.repo / FILES[0]).read_text()
        self.assertTrue(text.startswith("<!doctype html>\n" + SPEC["output"][0]["marker"]
                                        .split(", directly")[0]))
        tags = [t for t, _, _ in page.found]
        self.assertFalse({"script", "link", "img", "iframe"} & set(tags))
        policy = next(a["content"] for t, a, _ in page.found if "http-equiv" in a)
        self.assertRegex(policy, r"^default-src 'none'; style-src 'sha256-\S+' 'sha256-\S+'; "
                                 r"base-uri 'none'; form-action 'none'$")
        for css in re.findall(r"<style[^>]*>(.*?)</style>", text, re.S):
            digest = base64.b64encode(hashlib.sha256(css.encode()).digest()).decode()
            self.assertIn(f"'sha256-{digest}'", policy)
        self.assertEqual(tags.count("caption"), tags.count("table"))
        self.assertEqual(text.count("<caption>Values: "), len(page.charts()))
        for part in ("prefers-color-scheme: dark", "Refreshed 2026-12-22", "logarithmic",
                     "Covers Coding (weight 3), Debugging (weight 3)", "USD per million tokens",
                     "Cost per accepted task, USD"):
            self.assertIn(part, text)

    def test_m5_10_answer_first(self):
        owner = '[[route]]\ntask = "{}"\nmodel = "%s"\nlevel = "high"\nbasis = "owner"\n' \
                'reason = "R"\n' % LARGE
        both = owner.format("planning") + owner.format("review")
        form = {t["id"]: t for t in SPEC["text"]}["text.headline"]
        no_routes = (EXAMPLE[EXAMPLE.index("[[route]]"):], "")
        for pairs, extra, title in (
                ((), "", form["one"].replace("<model>", "Alpha Small 2")),
                ((), both, form["two"].replace("<model>", "Alpha Large 2", 1)
                                      .replace("<model>", "Alpha Small 2")),
                ((no_routes,), "", form["none"])):
            title = title.replace("<n>", "2").replace("<m>", "12")
            self.drawn(*pairs, extra=extra)
            text = (self.repo / FILES[0]).read_text()
            self.assertIn(f"<title>{title}</title>", text)
            self.assertIn(f"<h1>{title}</h1>", text)
            table = text.index("Recommendation for each task type")
            self.assertLess(table, text.index("<svg"))
            rows = text[table:text.index("</table>", table)]
            self.assertEqual(rows.count("<tr>"), 13)
            self.assertEqual("Within 10% of the best score" in rows, title != form["none"])

    def test_m5_11_and_12_theme(self):
        self.drawn()
        neutral = {n: Elements((self.repo / n).read_text()) for n in FILES}
        plain = (self.repo / "standards.toml").read_text()
        look = (BUNDLE / "theme.toml").read_text()
        (self.repo / "font.woff2").write_bytes(b"wOF2" + bytes(60))
        (self.repo / "logo.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
        (self.repo / "look.toml").write_text(look.replace("#2f5d62", "#5c1351") + (
            '[logo]\nfile = ["logo.svg", "logo.svg"]\nalt = "Sample"\n'
            '[[typeface]]\nfamily = "Sample"\nweight = "400"\nfile = "font.woff2"\n'))
        (self.repo / "standards.toml").write_text(plain + '\n[theme]\nfile = "look.toml"\n')
        self.assertEqual(self.run_check(), ([], [self.message("charts.old", "MRT-014")]))
        self.assertEqual(self.charts()[0], 0)
        self.assertEqual(self.run_check(), ([], []))
        for name in FILES:
            text = (self.repo / name).read_text()
            self.assertIn("#5c1351", text)
            self.assertNotIn("#2f5d62", text)
            data = [[{k: v for k, v in a.items() if k.startswith("data-")} for _, a, _ in e.found]
                    for e in (neutral[name], Elements(text))]
            self.assertEqual(*[[d for d in side if d] for side in data])
        page = (self.repo / FILES[0]).read_text()
        self.assertIn("font-src data:", page)
        self.assertIn("img-src data:", page)
        digest = standards.load_theme(self.repo, self.bundle, [])["digest"]
        self.assertRegex(page, rf"look\.toml, SHA-256 <code>{digest}</code>")
        (self.repo / "standards.toml").write_text(plain + "\n[theme]\nfile = 5\n")
        code, out = self.charts()[:2]
        self.assertEqual((code, "theme.file cannot be read" in out), (1, True))
        self.assertEqual((self.repo / FILES[0]).read_text(), page)
        (self.repo / "standards.toml").write_text(plain + '\n[theme]\nfile = "look.toml"\n')
        (self.repo / "look.toml").write_text(look.replace("#33352f", "#f0f0f0"))
        code, out = self.charts()[:2]
        self.assertEqual(code, 1)
        self.assertIn("look.toml", out)
        self.assertEqual((self.repo / FILES[0]).read_text(), page)
        self.assertEqual(self.run_check(), ([], []))

    def test_m5_4_svg_files(self):
        note = "Price view: shows token prices, not the cost of a task. Higher reasoning levels"
        self.drawn()
        svg = (self.repo / FILES[1]).read_text()
        self.assertEqual(Elements(svg).charts(), [("task-cost", "overall")])
        self.assertNotIn(note, svg)
        results = EXAMPLE[EXAMPLE.index("[[result]]"):EXAMPLE.index("[[route]]")]
        self.drawn((results, ""), ('basis = "own"', 'basis = "benchmark"'))
        svg = (self.repo / FILES[1]).read_text()
        self.assertEqual(Elements(svg).charts(), [("price", "overall")])
        self.assertIn(note, svg)
        self.assertIn("Subscription: the token price only hints", svg)
        for name in FILES[1:]:
            root = xml.etree.ElementTree.parse(self.repo / name).getroot()
            self.assertTrue(root.tag.endswith("svg"))
            self.assertIn("generated by standards.py model-charts",
                          (self.repo / name).read_text().split("\n")[1])

    def test_nothing_to_compare(self):
        self.file.write_text('schema = 1\nrefreshed = "2026-12-22"\n[selection]\n'
                             'focus = "design"\n')
        page = self.drawn()
        self.assertEqual(page.charts(), [])
        self.assertIn("No task type has a benchmark score",
                      (self.repo / FILES[0]).read_text())
        self.assertIn("No model has a value", (self.repo / FILES[1]).read_text())

    def test_no_overall_value_names_the_types(self):
        page = self.drawn(extra=(
            '[[benchmark]]\nid = "b2"\nname = "B2"\nversion = "1"\ntasks = ["review"]\n'
            'min = 0\nmax = 50\nbetter = "higher"\nsource = "a.md"\n[[score]]\n'
            'model = "beta-mini"\nlevel = "default"\nbenchmark = "b2"\nvalue = 10\n'
            'source = "a.md"\nchecked = "2026-12-22"\n'))
        self.assertNotIn(("price", "overall"), page.charts())
        self.assertIn("No model has a value for every covered task type. Covers Coding "
                      "(weight 3), Debugging (weight 3), Review and security (weight 3).",
                      (self.repo / FILES[0]).read_text())

    def test_m5_5_old(self):
        self.drawn(('prices"\nchecked = "2026-12-22"', 'prices"\nchecked = "2026-11-01"'))
        self.assertEqual((self.repo / FILES[0]).read_text().count("2026-11-01 (old)"), 1)

    def test_m5_6_7_stale_and_foreign(self):
        self.drawn()
        path = self.repo / FILES[1]
        path.write_text(path.read_text() + " ")
        stale = self.message("charts.stale", path=FILES[1]).removeprefix("models.toml: ")
        self.assertEqual(self.charts(args=True)[:2], (1, f"error: {stale}\n"))
        self.assertEqual(self.run_check(), ([], [self.message("charts.old", "MRT-014")]))
        path.write_text("by hand")
        foreign = self.message("charts.foreign", path=FILES[1]).removeprefix("models.toml: ")
        (self.repo / FILES[2]).unlink()
        self.assertEqual(self.charts()[:2], (1, f"error: {foreign}\n"))
        self.assertFalse((self.repo / FILES[2]).exists())

    def test_symlinked_target_is_refused(self):
        outside = self.repo.parent / "outside"
        outside.mkdir()
        (self.repo / "docs").symlink_to(outside)
        code, out, _ = self.charts()
        self.assertEqual(code, 1)
        self.assertIn("symlink", out)
        self.assertEqual(list(outside.iterdir()), [])

    def test_m5_8_no_data(self):
        for text, ident in ((None, "charts.no-file"),
                            ('schema = 1\n[selection]\nfocus = "research"\n', "charts.no-data")):
            if text:
                self.file.write_text(text)
            else:
                self.file.unlink(missing_ok=True)
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()), \
                    self.assertRaises(SystemExit) as e:
                standards.cmd_model_charts(self.repo, BUNDLE, False)
            want = self.message(ident).removeprefix("models.toml: ")
            self.assertEqual((e.exception.code, out.getvalue()), (1, f"error: {want}\n"))
        code, out, page = self.charts(('"software"', '"games"'))
        self.assertEqual((code, page), (1, None))
        self.assertIn("unknown focus games", out)

    def test_m5_9_markup_is_text(self):
        evil = '<script>alert(1)</script>'
        page = self.drawn(('name = "Alpha Large 2"', f'name = "{evil}\\"\'&"'),
                          ('reason = "No contract', 'reason = "<img src=x onerror=1>'))
        self.assertFalse({"script", "img"} & {t for t, _, _ in page.found})
        for name in FILES:
            self.assertNotIn(evil, (self.repo / name).read_text())
        root = xml.etree.ElementTree.parse(self.repo / FILES[1]).getroot()
        self.assertIn(evil + "\"'& (high)", [t.text for t in root.iter()])
        for tag, attrs, _ in page.found:
            if tag == "a":
                self.assertRegex(attrs["href"], "^(#|https://)")


class BundleDataTest(ModelCase):
    def test_m6_1_values(self):
        data = tomllib.loads((BUNDLE / "model-routing.toml").read_text())
        self.assertEqual(data["base"], DATA_FORMAT["base_list"])
        self.assertEqual({t.pop("id"): t for t in data["task"]}, DATA_FORMAT["task_types"])
        self.assertEqual([t for t in DATA_FORMAT["task_types"]], [
            t["id"] for t in tomllib.loads(
                (BUNDLE / "model-routing.toml").read_text())["task"]])
        self.assertEqual({f["id"]: f["front"] for f in data["focus"]}, DATA_FORMAT["focuses"])
        self.assertEqual([data[k] for k in (
            "schema", "max_age_days", "min_results", "near_best", "front_weight",
            "other_weight", "input_share")], [1, 30, 10, 0.9, 3, 1, 0.8])
        self.assertEqual((data["earlier"], data["earlier_versions"]),
                         (DATA_FORMAT["earlier_list"], 2))
        script = (REPO / "scripts/standards.py").read_text()
        for word in (*DATA_FORMAT["base_list"], *DATA_FORMAT["earlier_list"], "design-3d",
                     "debugging"):
            self.assertNotRegex(script, rf"\b{re.escape(word)}\b")

    def test_m6_1_lint(self):
        self.assertEqual(standards.lint_model_data(BUNDLE), [])
        self.bundle = self.repo.parent / "bundle"
        shutil.copytree(BUNDLE, self.bundle)
        path = self.bundle / "model-routing.toml"
        text = path.read_text()
        for new in ("colour = 1\n" + text, text.replace('"physics"]', '"cooking"]'),
                    "broken [", text + '\n[[focus]]\nid = "design"\nfront = ["coding"]\n'):
            path.write_text(new)
            found = standards.lint_model_data(self.bundle)
            self.assertEqual(len(found), 1, found)
            self.assertRegex(found[0], r"^model-routing\.toml: .*; fix: ")
            self.assertEqual(self.check(('"software"', '"games"')), ([], []))
            code, out, page = self.charts()
            self.assertEqual((code, page), (1, None))
            self.assertIn(found[0], out)

    def test_m6_2_text(self):
        text = (BUNDLE / "model-routing.md").read_text()
        self.assertIn(EXAMPLE.strip(), text)
        for t in DATA_FORMAT["task_types"].values():
            self.assertIn(f"{t['title']}: {t['examples']}", text)
        for cited in ("BUD-015", "BUD-020", "ABL-015"):
            self.assertIn(cited, text)
        for name, rule in (("agent-execution-budget.md", "BUD-015"),
                           ("agent-execution-budget.md", "BUD-020"),
                           ("agent-building.md", "ABL-015")):
            other = (BUNDLE / name).read_text()
            body = other[other.index(f"- **{rule}**"):]
            self.assertIn("(model-routing.md", body[:body.index("\n- **", 5)])


if __name__ == "__main__":
    unittest.main()
