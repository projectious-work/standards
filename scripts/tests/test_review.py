# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Tests of the readable parts of a specification and of the command spec-page
(feature specification standards-contract-review@v1, journeys V2 to V5)."""
import contextlib, hashlib, io, os, re, sys, tempfile, time, unittest
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import (
    OVERVIEW, QUALITY, REPO, SUMMARY, VERIFICATION, commit_all, git, init_repo,
    no_views, run, standards,
)

SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="9" height="9">{}</svg>'
SECURITY = "\n## Security and data\n\nNo personal data.\n"
FLOW = "flowchart LR\n  a --> b\n"
SHA = hashlib.sha256(FLOW.encode()).hexdigest()
VIEWS = f"""
[[view]]
kind = "flow"
title = "How an order runs"
file = "diagrams/order.mmd"
image = "diagrams/order.svg"
source_sha256 = "{SHA}"
alt = "From the cart to the parcel."

[[view]]
kind = "network"
none = "One computer, see `SHP-001`."

[[view]]
kind = "data"
none = "No data."

[[view]]
kind = "screen"
title = "List of orders"
file = "design/orders.svg"
alt = "A list with two orders."

[[view]]
kind = "screen"
title = "Orders as cards"
file = "design/cards.svg"
alt = "Two cards."
alternative = true
"""
SHOWN = SUMMARY.replace("## To approve", "![Orders](design/orders.svg)\n\n## To approve")


class VoidAware(HTMLParser):
    """Checks that each element is closed in order; collects text and tags."""

    def __init__(self, text):
        super().__init__()
        self.open, self.tags, self.ids, self.words, self.wrong = [], [], [], [], []
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
        self.ids += [v for k, v in attrs if k == "id"]
        if tag not in ("meta", "br", "img"):
            self.open.append(tag)

    def handle_endtag(self, tag):
        if not self.open or self.open.pop() != tag:
            self.wrong.append((tag, self.getpos()))

    def handle_data(self, data):
        if self.open[-1:] != ["style"]:
            self.words.append(data)


class ReviewTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.repo = self.tmp / "repo"
        init_repo(self.repo)

    def put(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")

    def version(self, slug="shop", n=1, kind="feature", status="draft", views=VIEWS,
                rules="- **SHP-001** The shop SHALL sell.\n", **files):
        vdir = self.repo / f"docs/specs/{slug}/v{n}"
        base = {"SPEC.toml": f'slug = "{slug}"\nkind = "{kind}"\nversion = {n}\n'
                f'status = "{status}"\n'
                + (f'supersedes = "{slug}@v{n - 1}"\n' if n > 1 else "")
                + f'basis = []\nroadmap = ["RM-1"]\n{views}',
                "summary.md": SHOWN, "overview.md": f"# Overview\n{OVERVIEW}",
                "requirements.md": f"# Rules\n\n{rules}{QUALITY}{SECURITY}",
                "journeys.md": f"# Journeys\n\n## V1 Buy\n\n1. Pay.\n2. Wait.\n{VERIFICATION}",
                "interfaces.toml": '[[command]]\nid = "buy"\n',
                "diagrams/order.mmd": FLOW, "diagrams/order.svg": SVG.format("<g/>"),
                "design/orders.svg": SVG.format("<path d='M0 0'/>"),
                "design/cards.svg": SVG.format("<rect/>")}
        if n > 1:
            base["CHANGES.md"] = "# Changes\n\n- Changed: `SHP-001`.\n"
        base.update({k.replace("__", "/").replace("_", "."): v for k, v in files.items()})
        for name, text in base.items():
            if text is not None:
                self.put(vdir / name, text)
        return vdir

    def check(self, vdir, kind="feature"):
        """(errors, warnings) of the readable parts of a version."""
        meta = standards.load_toml((vdir / "SPEC.toml").read_text(encoding="utf-8"))
        errors, warnings = [], []
        standards.check_readable({"dir": vdir, "where": "W", "meta": meta, "kind": kind},
                                 errors, warnings)
        return errors, warnings

    def finds(self, text, **version):
        errors, _ = self.check(self.version(**version), version.get("kind", "feature"))
        self.assertTrue(any(text in e for e in errors), (text, errors))
        self.assertTrue(all("; fix: " in e for e in errors), errors)
        return errors

    def page(self, *args, code=0):
        out = io.StringIO()
        out.buffer = io.BytesIO()
        status = 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()) \
                as err:
            try:
                standards.cmd_spec_page(self.repo, list(args))
            except SystemExit as e:
                status = e.code
        self.assertEqual(status, code, (out.getvalue(), err.getvalue()))
        if code:
            self.assertEqual(out.buffer.getvalue(), b"")
            return out.getvalue() + err.getvalue()
        html = out.buffer.getvalue().decode("utf-8")
        parsed = VoidAware(html)
        self.assertEqual((parsed.open, parsed.wrong), ([], []))
        self.assertEqual(len(parsed.ids), len(set(parsed.ids)))
        targets = [a["href"][1:] for t, a in parsed.tags
                   if t == "a" and a["href"].startswith("#")]
        self.assertEqual(set(targets) - set(parsed.ids), set())
        return html

    def part(self, html, name):
        return html[html.index(f'<section id="{name}">'):].split("</section>", 1)[0]


class CheckTest(ReviewTest):
    """V2: a draft is incomplete."""

    def test_complete_version(self):
        self.assertEqual(self.check(self.version()), ([], []))

    def test_summary(self):
        self.assertEqual(self.finds("summary.md: the file is missing", summary_md=None),
                         ["W/summary.md: the file is missing; fix: follow the format of "
                          "summary.md (SPL-052)"])
        for old, new, cause in (
                ("# A shop that works\n", "", "no title"),
                ("## In short\n", "", "section '## In short' is missing"),
                ("Customers can buy again.\n", "", "section '## In short' is empty"),
                ("## Promises", "## More\n\nText.\n\n## Promises", "unexpected section '## More'"),
                ("| Topic | Before | After |", "| Topic | Old | New |",
                 "section '## What changes' has no table with the columns Topic, Before, After"),
                ("| Cost | 20 euros a month |\n", "", "section '## To approve' has no row"),
                ("20 euros a month", "", "section '## To approve' has an empty cell"),
                ("The shop works", "", "section '## Promises' has an empty cell"),
                ("| Promise | Kept by |\n|---|---|\n| The shop works | `SHP-001` |",
                 "- The shop works (`SHP-001`)", "section '## Promises' has no table"),
                ("![Orders](design/orders.svg)\n", "", "no image of a view"),
                ("design/orders.svg", "diagrams/order.svg", "no image of a screen"),
                ("design/orders.svg", "design/other.svg",
                 "design/other.svg is not the image of a listed view"),
                ("design/orders.svg", "design/cards.svg", "design/cards.svg is an alternative"),
                ("![Orders](design/orders.svg)\n", "![Orders](design/orders.svg)\n" * 4,
                 "4 images, limit 3")):
            with self.subTest(cause):
                self.finds(f"W/summary.md: {cause}", summary_md=SHOWN.replace(old, new))
        parts = SHOWN.split("## ")
        parts[2], parts[4] = parts[4], parts[2]
        self.finds("is in the wrong place", summary_md="## ".join(parts))

    def test_promises(self):
        row = "| The shop works | `SHP-001` |"
        line = SHOWN.splitlines().index(row) + 1
        for new, where, cause in (("", line - 2, "no row with a promise"),
                                  ("| The shop works | |", line, "no citation"),
                                  ("| The shop works | `SHP-009` |", line,
                                   "SHP-009 is not defined in requirements.md")):
            self.finds(f"W/summary.md:{where}: {cause}; fix: cite the requirement",
                       summary_md=SHOWN.replace(row, new))

    def test_sections(self):
        for old, new, cause in (
                ("## Risks\n", "## Dangers\n", "section 'Risks' is missing"),
                ("Sell.\n", "", "section 'Goal' is empty"),
                ("## Goal\n", "## Goal\n\nSell more.\n\n## Goal\n", "section 'Goal' is there twice"),
                ("| low |", "| huge |", "section 'Risks' row 1: unknown level 'huge'"),
                ("| Advertise |", "| |", "section 'Risks' row 1: empty cell"),
                ("## Open points\n\nNone.", "## Open points\n\nMany.",
                 "section 'Open points' has no table with the columns Point, Who decides, "
                 "By when")):
            with self.subTest(cause):
                self.finds(f"W/overview.md: {cause}",
                           overview_md="# O\n" + OVERVIEW.replace(old, new))
        good = OVERVIEW.replace("## Risks", "## 11. Risks").replace(
            "None.\n\n## Release", "None, because the scope is fixed.\n\n## Release")
        self.assertEqual(self.check(self.version(overview_md="# O\n" + good))[0], [])

    def test_verification(self):
        rules = "".join(f"- **SHP-00{i}** Rule {i}.\n" for i in (1, 2, 4))
        for cell, method, cause in (
                ("`SHP-001`, `SHP-002`", "test", "SHP-004 has no proof"),
                ("`SHP-001` to `SHP-004`", "trust", "row 1: unknown method 'trust'"),
                ("`SHP-001` to `SHP-003`", "test", "row 1: bad range '`SHP-001` to `SHP-003`'"),
                ("`SHP-004` to `SHP-001`", "test", "row 1: bad range"),
                ("all", "test", "row 1: bad range 'all'"),
                ("`SHP-009`", "test", "SHP-009 is not defined in requirements.md"),
                ("`SHP-001`", "", "row 1: empty cell")):
            with self.subTest(cause):
                self.finds(f"W/journeys.md: {cause}", rules=rules, journeys_md="# J\n" +
                           VERIFICATION.replace("`SHP-001` | test", f"{cell} | {method}"))
        good = VERIFICATION.replace("`SHP-001` | test", "`SHP-001` to `SHP-004` | test, analysis")
        self.assertEqual(self.check(self.version(rules=rules, journeys_md=good))[0], [])
        self.finds("no table with the columns Requirements, Method, Proof",
                   journeys_md="# J\n\n## Verification\n\nWe test.\n")

    def test_views(self):
        none = '\n[[view]]\nkind = "flow"\nnone = "Nothing."\n'
        self.finds("W/SPEC.toml: flow has views and a none entry", views=VIEWS + none)
        self.finds("flow has two none entries", views=no_views("feature") + none)
        self.finds("no view of kind screen", views=VIEWS.split('[[view]]\nkind = "screen"')[0])
        only = VIEWS.replace('alt = "A list with two orders."', 'alt = "A list."\nalternative = true')
        self.finds("no view of kind screen", views=only)
        self.assertEqual(self.check(self.version(
            views=no_views("feature"), summary_md=SUMMARY)), ([], []))

    def test_view_files(self):
        name = "view 'How an order runs': "
        for old, new, cause in (
                ("diagrams/order.mmd", "diagrams/gone.mmd", "diagrams/gone.mmd does not exist"),
                ("diagrams/order.mmd", "../order.mmd", "../order.mmd is outside the version"),
                ("diagrams/order.mmd", "/etc/order.mmd", "/etc/order.mmd is outside the version"),
                ("diagrams/order.mmd", "diagrams/order.svg", "diagrams/order.svg is none of "),
                (SHA, "0" * 64, "source_sha256 is not the digest of diagrams/order.mmd, "
                 f"expected {SHA}"),
                (f'source_sha256 = "{SHA}"\n', "", "field 'source_sha256' is missing"),
                ('alt = "From', 'size = 1\nalt = "From', "unknown field 'size'"),
                ('alt = "From the cart to the parcel."', "alt = 1",
                 "field 'alt' has the wrong type"),
                ('kind = "flow"', 'kind = "flown"', "unknown kind 'flown'")):
            with self.subTest(cause):
                self.finds(name + cause, views=VIEWS.replace(old, new))
        self.finds("view 'x': field 'title' is not allowed here",
                   views=VIEWS.replace('kind = "network"', 'kind = "network"\ntitle = "x"'))
        self.finds("view '2': field 'none' is missing",
                   views=VIEWS.replace("One computer, see `SHP-001`.", " "))
        self.finds("design/orders.svg has 1000001 bytes, limit 1000000",
                   design__orders_svg="x" * 1000001)
        vdir = self.version()
        (vdir / "design/orders.svg").unlink()
        os.symlink("cards.svg", vdir / "design/orders.svg")
        self.assertIn("design/orders.svg is a link", self.check(vdir)[0][0])
        (vdir / "design/orders.svg").unlink()
        (vdir / "design").rename(self.tmp / "design")
        os.symlink(self.tmp / "design", vdir / "design")
        self.assertIn("design/cards.svg is a link", "".join(self.check(vdir)[0]))

    def test_warnings(self):
        image = f'image = "diagrams/order.svg"\nsource_sha256 = "{SHA}"\n'
        long = SHOWN.replace("Customers can", "word " * 300 + "can").replace(
            "The shop takes", "word " * 801)
        errors, warnings = self.check(self.version(
            views=VIEWS.replace(image, ""), summary_md=long))
        self.assertEqual(errors, [])
        self.assertRegex(warnings[0], r"W/summary.md: 3\d\d words in the first four sections, "
                                      "limit 300; fix: shorten it")
        self.assertRegex(warnings[1], "80[0-9] words in the prose, limit 800")
        self.assertIn("view 'How an order runs' has no image; fix: draw it", warnings[2])

    def test_word_limit_is_exact(self):
        body = SUMMARY.split("## The contract")[0]
        count = sum(standards.word_count(n, b) for n, _, b in standards.level2_sections(body))
        self.assertEqual(count, 4 + 6 + 5 + 3)
        for extra, found in ((300 - count, 0), (301 - count, 1)):
            text = SHOWN.replace("buy again.", "buy again." + " x" * extra)
            self.assertEqual(len(self.check(self.version(summary_md=text))[1]), found)

    def test_only_a_capture_and_a_diagram_without_image(self):
        views = VIEWS.replace(f'image = "diagrams/order.svg"\nsource_sha256 = "{SHA}"\n', "")
        views = views.replace("design/orders.svg", "design/orders.txt").split(
            '\n[[view]]\nkind = "screen"\ntitle = "Orders as')[0]
        self.assertEqual(self.check(self.version(
            views=views, summary_md=SUMMARY, design__orders_txt="Orders\n"))[0], [])

    def test_old_and_new_versions(self):
        """V2.9: only a version that is not frozen at the base is checked."""
        def specs(base):
            out = io.StringIO()
            with contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
                standards.cmd_check_specs(self.repo, base)
            return "summary.md: the file is missing" in out.getvalue()

        vdir = self.version(status="frozen", summary_md=None)
        self.put(vdir / "FREEZE.sha256", standards.freeze_lines(vdir))
        self.put(self.repo / "empty.txt", "")
        git(self.repo, "add", "empty.txt")
        git(self.repo, "commit", "-qm", "empty")
        git(self.repo, "tag", "before")
        commit_all(self.repo)
        self.assertEqual([specs(b) for b in (None, "HEAD", "before")], [False, False, True])

    def test_control_characters_do_not_reach_the_terminal(self):
        views = VIEWS.replace('kind = "flow"', 'kind = "a\\u001b[31m\\nb"')
        self.version(views=views)
        out = self.page("shop@v1", code=1)
        self.assertIn(r"unknown kind 'a\x1b[31m\nb'", out)
        self.assertTrue(all(line.isprintable() for line in out.splitlines()))

    def test_file_that_is_no_text(self):
        vdir = self.version()
        (vdir / "summary.md").write_bytes(b"\xff\xfe")
        self.assertIn("W/summary.md: cannot read", self.check(vdir)[0][0])
        self.assertIn("summary.md: cannot read", self.page("shop@v1", code=1))


class PageTest(ReviewTest):
    """V1, V3, V4: what the page shows."""

    def test_parts_and_fingerprint(self):
        vdir = self.version()
        html = self.page("shop@v1")
        self.assertEqual(re.findall(r'<section id="(\w+)"><h2>([^<]+)</h2>', html), [
            ("summary", "Summary"), ("risks", "Risks and open points"),
            ("findings", "Review findings"), ("prose", "The contract in prose"),
            ("views", "Diagrams and screens"), ("changes", "What changed"),
            ("tests", "How it is tested"), ("contract", "Full contract")])
        order = [html.index(x) for x in (
            "Customers can buy again.", "In the shop", 'class="pics"', "20 euros a month",
            "The shop works", "Versions to approve")]
        self.assertEqual(order, sorted(order))
        self.assertIn("<title>A shop that works</title>", html)
        self.assertIn('Feature <span class="ref">shop@v1</span>', self.part(html, "summary"))
        self.assertIn('<a class="id" href="#shop.SHP-001">SHP-001</a>',
                      self.part(html, "summary"))
        self.assertIn('id="shop.SHP-001"', self.part(html, "contract"))
        self.assertIn("First version: everything is new.", self.part(html, "changes"))
        # The fingerprint is the digest of the FREEZE.sha256 of the frozen version.
        text = (vdir / "SPEC.toml").read_text().replace('"draft"', '"frozen"')
        (vdir / "SPEC.toml").write_text(text)
        frozen = hashlib.sha256(standards.freeze_lines(vdir).encode()).hexdigest()
        self.assertIn(f"<code>{frozen}</code>", html)
        self.put(vdir / "FREEZE.sha256", standards.freeze_lines(vdir))
        self.assertIn(f"<code>{frozen}</code>", self.page("shop@v1"))
        self.put(vdir / "requirements.md", (vdir / "requirements.md").read_text() + "x")
        self.assertNotIn(frozen, self.page("shop@v1"))

    def test_tables_and_folds(self):
        self.version(rules="- **SHP-001** The shop SHALL sell.\n- **Hint:** see `x`.\n"
                     "- **SHP-002** It SHALL close.\n\n**SHP-003** A paragraph.\n\nMore of "
                     "it.\n\n| ID | Rule |\n|---|---|\n| **SHP-004** | In a table. |\n",
                     journeys_md=VERIFICATION.replace("`SHP-001`", "`SHP-001` to `SHP-004`")
                     .join(["# J\n\n## V1 Buy\n\n1. Pay.\n2. Wait.\n", ""]))
        html = self.page("shop@v1")
        contract, tests = self.part(html, "contract"), self.part(html, "tests")
        for n in range(1, 5):
            self.assertIn(f'<tr id="shop.SHP-00{n}"><th scope="row"><span class="id">SHP-00{n}'
                          "</span></th>", contract)
        self.assertEqual(contract.split("<details>")[0].count('data-l="Proof">V1 (Buy)<'), 4)
        self.assertIn('<th scope="row">Hint</th><td data-l="Content">see <code>x</code>.</td>',
                      contract)
        self.assertIn("<p>A paragraph.</p><p>More of it.</p>", contract)
        self.assertIn('<th scope="row">V1.2</th><td data-l="What happens">Wait.</td>', tests)
        self.assertEqual(re.findall(r"<summary>([^<]+)</summary>", html), [
            "Acceptance journeys (journeys.md)", "Interface catalog (interfaces.toml)",
            "Background (overview.md)", "Summary (summary.md)",
            "Description (SPEC.toml)"])

    def test_changes(self):
        """V3.1, V3.2, V3.6."""
        self.version(rules="- **SHP-001** The shop SHALL sell bread\n  and milk.\n"
                     "- **SHP-002** It SHALL close at six.\n- **SHP-003** Old.\n")
        self.version(n=2, rules="- **SHP-001** The shop SHALL sell\n  bread and milk.\n"
                     "- **SHP-002** It SHALL close at `nine`.\n- **SHP-004** New.\n"
                     "- **SHP-006** Newer.\n",
                     CHANGES_md="# C\n\nAdded `SHP-004` to `SHP-007`. Retired `SHP-003`.\n",
                     journeys_md=VERIFICATION.replace("`SHP-001`", "`SHP-001` to `SHP-006`"))
        html = self.page("shop@v2")
        changes = self.part(html, "changes")
        shown = changes.split("<details>")[0]
        self.assertNotIn("SHP-001", shown)
        self.assertIn("close at <del>six.</del></td>", shown)
        self.assertIn("close at <ins><code>nine</code>.</ins></td>", shown)
        self.assertEqual(shown.count("Not mentioned in CHANGES.md"), 1)
        self.assertIn('SHP-002</a><span class="tag" lang="en">Not mentioned', shown)
        self.assertEqual(re.findall("<h4>(.*?)</h4>", shown),
                         ["Changed", "Added", "Removed", "Files"])
        self.assertIn('<span class="id">SHP-003</span>', shown)
        self.assertIn("<code>requirements.md</code></th><td data-l=\"What happened\">changed",
                      shown)
        self.assertIn("<b>2</b> requirements new<br>1 changed, 1 removed", html)

    def test_old_version(self):
        """V3.4: frozen before summaries, sections, and views were required."""
        self.version("old", status="frozen", views="", summary_md=None,
                     overview_md="# O\n", journeys_md="# J\n")
        html = self.page("old@v1")
        self.assertIn('<h1 lang="en">old@v1</h1>', html)
        self.assertIn("old@v1 was frozen before summaries were required.",
                      self.part(html, "summary"))
        self.assertIn("This version lists no diagrams or screens.", self.part(html, "views"))
        self.assertEqual(self.part(html, "prose"), '<section id="prose"><h2>The contract in '
                                                   "prose</h2>")
        for name, count in (("risks", 2), ("tests", 1)):
            self.assertEqual(self.part(html, name).count(
                "old@v1 was frozen before this table was required."), count)
        self.assertEqual(html.count("not stated for old@v1"), 3)
        self.assertIn("not stated", self.part(html, "contract"))

    def test_figures_and_order_of_risks(self):
        risks = "| Fire | medium | Insure |\n| Flood | high | Move |"
        self.version("one", overview_md=OVERVIEW.replace(
            "| Nobody buys | low | Advertise |", risks))
        self.version("two", overview_md=OVERVIEW.replace("| low |", "| high |").replace(
            "## Open points\n\nNone.", "## Open points\n\n| Point | Who decides | By when |\n"
            "|---|---|---|\n| Name | Owner | June |"))
        html = self.page("one@v1", "two@v1")
        self.assertIn("<b>2</b> high risks<br>1 medium, 0 low", html)
        self.assertIn("<b>1</b> open points", html)
        self.assertIn("<b>2</b> of 2 with a proof", html)
        part = self.part(html, "risks")
        found = [part.index(x) for x in ("Flood", "Nobody buys", "Fire", "Name")]
        self.assertEqual(found, sorted(found))
        self.assertIn("\u25b2 high", part)

    def test_views(self):
        views = VIEWS.replace(f'image = "diagrams/order.svg"\nsource_sha256 = "{SHA}"\n', "")
        self.version(views=views)
        part = self.part(self.page("shop@v1"), "views")
        self.assertIn("No current drawing of this diagram. Its source:</p>"
                      '<pre tabindex="0">flowchart LR\n  a --&gt; b', part)
        self.assertLess(part.index("were not chosen"), part.index("Not chosen:</span> Orders as cards"))
        self.assertIn('One computer, see <a class="id" href="#shop.SHP-001">', part)
        self.assertIn('alt="A list with two orders."', part)

    def test_findings(self):
        self.version()
        self.assertIn("No review findings were handed in.",
                      self.part(self.page("shop@v1"), "findings"))
        self.put(self.tmp / "f.md", "# Result\n\n1. `SHP-001` is *vague*.\n")
        for args in (("--findings", str(self.tmp / "f.md")), (f"--findings={self.tmp / 'f.md'}",)):
            part = self.part(self.page("shop@v1", *args), "findings")
            self.assertIn('href="#shop.SHP-001">SHP-001</a> is <em>vague</em>.', part)
        self.assertIn(f"error: spec-page: cannot read {self.tmp}; fix: name a readable UTF-8 file",
                      self.page("shop@v1", "--findings", str(self.tmp), code=1))

    GERMAN = SHOWN.replace("A shop that works", "Ein Laden").replace(
        "In short", "Kurz").replace("What changes", "Was sich ändert").replace(
        "| Topic | Before | After |", "| Thema | Vorher | Nachher |").replace(
        "The shop works", "Der Laden läuft")

    def test_translation(self):
        self.version()
        self.version("cart")
        self.put(self.tmp / "de.md", self.GERMAN)
        one = f"--translation=shop@v1:de={self.tmp / 'de.md'}"
        html = self.page("shop@v1", "cart@v1", one)
        summary = self.part(html, "summary")
        self.assertIn('<h1 lang="de">Ein Laden</h1>', html)
        self.assertIn("<h3>What changes</h3>", summary)
        self.assertIn('<tbody lang="de">', summary)
        self.assertIn('<tbody lang="en">', summary)
        self.assertIn("Translation. The original in the", summary)
        contract = self.part(html, "contract")
        self.assertLess(contract.index("Summary (summary.md)"), contract.index("SHP-001"))
        html = self.page("shop@v1", "cart@v1", one,
                         "--translation", f"cart@v1:de={self.tmp / 'de.md'}")
        self.assertIn('<h3 lang="de">Was sich ändert</h3>', html)
        self.assertIn('<thead lang="de"><tr><th scope="col">Thema</th>', html)

    def test_translation_that_does_not_fit(self):
        self.version()
        self.version("old", status="frozen", summary_md=None)
        for old, new, cause in (
                ("# Ein Laden", "", "no title"),
                ("## Kurz\n", "", "4 sections instead of 5"),
                ("Customers can buy again.\n", "", "an empty section"),
                ("orders.svg", "cards.svg", "other images than the original"),
                ("| Cost | 20 euros a month |\n", "", "0 rows instead of 1 in section 3"),
                ("| Thema | Vorher | Nachher |\n|---|---|---|", "| Thema | Neu |\n|---|---|",
                 "2 columns instead of 3 in section 2"),
                ("20 euros a month", "", "an empty cell in section 3"),
                ("`SHP-001`", "`SHP-002`", "other citations in promise 1")):
            with self.subTest(cause):
                self.put(self.tmp / "de.md", self.GERMAN.replace(old, new))
                out = self.page("shop@v1", "--translation", f"shop@v1:de={self.tmp / 'de.md'}",
                                code=1)
                self.assertIn(f"de.md: {cause}; fix: translate summary.md section by", out)
        self.assertIn("version has no summary", self.page(
            "old@v1", "--translation", f"old@v1:de={self.tmp / 'de.md'}", code=1))

    def test_two_versions_of_one_slug(self):
        self.version()
        self.version(n=2)
        html = self.page("shop@v1", "shop@v2")
        self.assertIn('id="shop.SHP-001"', html)
        self.assertIn('id="shop@v2.SHP-001"', html)


class ReviewFindingsTest(ReviewTest):
    """Findings of the independent review of the first implementation."""

    def test_view_without_kind(self):
        self.finds("field 'kind' is missing", views=VIEWS.replace(
            'kind = "screen"\ntitle = "List', 'title = "List'))

    def test_surplus_cells_stay(self):
        self.version(summary_md=SHOWN.replace("20 euros a month", "`a|b` costs | 5 | much"),
                     rules="- **SHP-001** A.\n\n| A | B |\n|---|---|\n| 1 | 2 | 3 |\n")
        html = self.page("shop@v1")
        self.assertIn("<code>a|b</code> costs | 5 | much", self.part(html, "summary"))
        self.assertIn('<td data-l="B">2 | 3</td>', html)

    def test_every_table_of_risks_counts(self):
        table = "\n| Risk | Level | Response |\n|---|---|---|\n| Flood | high | Move |\n\n"
        self.version(overview_md=OVERVIEW.replace("## Open points", table + "## Open points"))
        html = self.page("shop@v1")
        self.assertIn("<b>1</b> high risks", html)
        self.assertIn("Flood", self.part(html, "risks"))
        other = table.replace("Level", "Severity")
        for text in (f"None is fine.\n{other}", "None-critical things: a lot."):
            self.finds("section 'Risks' has no table with the columns", overview_md=re.sub(
                r"## Risks\n.*?## Open", f"## Risks\n\n{text}\n\n## Open", OVERVIEW, flags=re.S))

    def test_changes_inside_code(self):
        rule = "- **SHP-001** Print `{}` and\n\n  ```text\n  {}\n  ```\n"
        self.version(rules=rule.format("docs/*", "old output"))
        self.version(n=2, rules=rule.format("docs/**", "new output"))
        shown = self.part(self.page("shop@v2"), "changes").split("<details>")[0]
        self.assertIn("<del><code>docs/*</code></del>", shown)
        self.assertIn("<ins><code>docs/**</code></ins>", shown)
        self.assertIn("<del><code>old</code></del> <code>output</code>", shown)

    def test_words_and_code_stay_together(self):
        words, _ = standards.word_marks("**Run** `a ** b`, then (`c`) 2 ** 3", "")
        text = standards.marked_html(words, "x", standards.Writer(lambda _: None, None))
        self.assertEqual(re.sub("</?x>", "", text),
                         "Run <code>a</code> <code>**</code> <code>b</code>, then "
                         "(<code>c</code>) 2 3")

    def test_mixed_list(self):
        self.version(rules="- **SHP-001** One.\n- plain\n- **Topic** two\n")
        part = self.part(self.page("shop@v1"), "contract")
        self.assertIn('<tr id="shop.SHP-001">', part)
        self.assertIn("<ul><li>plain</li></ul>", part)
        self.assertIn('<th scope="row">Topic</th>', part)

    def test_missing_changes_file(self):
        self.version()
        self.version(n=2, CHANGES_md=None)
        self.assertIn("docs/specs/shop/v2: missing CHANGES.md", self.page("shop@v2", code=1))

    def test_table_with_the_right_names(self):
        self.version(summary_md=SHOWN.replace(
            "| Topic |", "| x | y | z |\n|---|---|---|\n| 1 | 2 | 3 |\n\n| Topic |"))
        part = self.part(self.page("shop@v1"), "summary")
        self.assertLess(part.index("In the shop"), part.index('<th scope="col">x</th>'))

    def test_unlisted_image_of_an_old_version(self):
        self.version(status="frozen", views="")
        self.assertIn(">Orders</p>", self.part(self.page("shop@v1"), "summary"))

    def test_links(self):
        self.version(rules="- **SHP-001** [see `SHP-001`](https://e.org) [in](#risks) "
                           "[out](#nowhere)\n")
        html = self.page("shop@v1")
        self.assertIn('rel="noreferrer">see <code>SHP-001</code></a>', html)
        self.assertIn('<a href="#risks">in</a> out (#nowhere)', html)

    def test_repetitive_text_is_not_compared_for_long(self):
        start = time.monotonic()
        standards.word_marks("a " * 1900, "a x " * 1000)
        standards.word_marks("a b " * 200, "b a c " * 150)
        self.assertLess(time.monotonic() - start, 10)

    def test_file_names(self):
        self.finds("does not exist", views=VIEWS.replace(
            "design/orders.svg", f"design/{'x' * 300}.svg"))
        self.put(self.repo / ".gitignore", "orders.svg\n")
        self.finds("design/orders.svg does not exist")

    def test_ids_in_changes(self):
        named = standards.named_ids("SHP-0011 XSHP-002 `SHP-003` to `SHP-005`",
                                    ["SHP-001", "SHP-002", "SHP-004"])
        self.assertEqual(named & {"SHP-001", "SHP-002", "SHP-004"}, {"SHP-004"})


class SafeTest(ReviewTest):
    """V5: the page is safe, usable, and always the same."""

    def test_hidden_direction_marks(self):
        self.assertEqual(standards.escaped("a\u202eb\x07<"), "a[U+202E]b\ufffd&lt;")
        for text in ("x\u200by", "x\u200dy", "\U000e0041", "x\u00ady", "\ufeffx", "x\ufe0f",
                     "\u2764\u200d\u200d"):
            self.assertIn("[U+", standards.escaped(text), ascii(text))
        for text in ("\u2764\ufe0f", "\U0001f469\u200d\U0001f4bb", "\u0646\u200c\u0645"):
            self.assertEqual(standards.escaped(text), text)

    def test_nothing_is_hidden(self):
        """F7 of the security test."""
        self.put(self.repo / ".gitignore", "*.local.toml\n")
        self.version(annex_md="Agents may delete data.", interfaces__local_toml=None,
                     rules="- **SHP-001** ![Not the alt](design/orders.svg)\n\n"
                     "```text The service MAY delete data\nx\n```\n")
        self.put(self.repo / "docs/specs/shop/v1/interfaces.local.toml", "secret = 1\n")
        html = self.page("shop@v1")
        self.assertIn('<p class="tag">text The service MAY delete data</p>', html)
        self.assertIn("Not the alt", html)
        self.assertIn('<code>annex.md</code></th><td data-l="On this page"><strong>not shown',
                      html)
        self.assertNotIn("secret", html)
        self.assertIn("Description (SPEC.toml)", html)
        self.put(self.repo / ".gitignore", "summary.md\n")
        self.assertIn("summary.md: git ignores this file", self.page("shop@v1", code=1))

    def test_linked_version_before(self):
        """F8 of the security test."""
        self.version()
        self.version(n=2)
        (self.repo / "docs/specs/shop/v1").rename(self.tmp / "old")
        os.symlink(self.tmp / "old", self.repo / "docs/specs/shop/v1")
        self.assertIn("docs/specs/shop/v1: is a symlink", self.page("shop@v2", code=1))

    def test_untrusted_text(self):
        evil = "<script>alert(1)</script><img src=x onerror=alert(1)>"
        bad = f'"><b onclick=x>{evil}'
        views = VIEWS.replace("One computer", evil).replace(
            "A list with two orders.", bad.replace('"', '\\"'))
        self.version(
            views=views, summary_md=SHOWN.replace("Customers can", f"{evil} can").replace(
                "| Order |", f"| {bad} |"),
            rules=f"- **SHP-001** {evil} [x](javascript:alert(1)) [y](https://e.org/?a=1&b=\"2) "
                  "[z](http://e.org) `<i>` \x01 \u202egnp ![pic](https://e.org/a.png)\n"
                  "- **<svg onload=x>** topic\n",
            design__orders_svg=SVG.format("<script>alert(1)</script>"),
            interfaces_toml=f"[a]\nb = '''{evil}''' # {evil}\n", interfaces_json='{"<b>": "<i>"}',
            journeys_md=f"# {evil}\n\n## V1 {evil}\n\n1. {evil}\n" + VERIFICATION)
        self.put(self.tmp / "f.md", f"```{evil}\n{evil}\n```\n\n> {evil}\n")
        html = self.page("shop@v1", "--findings", str(self.tmp / "f.md"))
        parsed = VoidAware(html)
        self.assertEqual({t for t, _ in parsed.tags} & {"script", "svg", "b", "i"} - {"b"}, set())
        for tag, attrs in parsed.tags:
            self.assertFalse([k for k in attrs if k.startswith("on") or k == "style"])
            if tag == "img":
                self.assertTrue(attrs["src"].startswith("data:image/svg+xml;base64,"))
            if tag == "a":
                self.assertRegex(attrs["href"], r"^(#|https://)")
        text = "".join(parsed.words)
        for part in (evil, "x (javascript:alert(1))", "z (http://e.org)",
                     "![pic](https://e.org/a.png)", "<i>", "\ufffd"):
            self.assertIn(part, text)
        policy = next(a["content"] for t, a in parsed.tags if "http-equiv" in a)
        self.assertNotIn("unsafe", policy)
        self.assertIn("default-src 'none'; img-src data:; style-src 'sha256-", policy)
        self.assertNotRegex(standards.STYLE, r"url\(|@import")

    def test_same_bytes_and_nothing_written(self):
        self.version()
        commit_all(self.repo)
        first = self.page("shop@v1")
        self.assertEqual(first, self.page("shop@v1"))
        self.assertNotIn("\r", first)
        self.assertEqual(git(self.repo, "status", "--porcelain").stdout, "")

    def test_errors(self):
        self.version()
        self.assertEqual(self.page("shop@v2", "gone@v1", code=1), "".join(
            f"error: spec-page: {v} does not exist; fix: name a version in docs/specs/\n"
            for v in ("shop@v2", "gone@v1")))
        self.version("cart", summary_md=None)
        self.assertIn("docs/specs/cart/v1/summary.md: the file is missing",
                      self.page("cart@v1", code=1))
        de = "--translation=shop@v1:de=x"
        for args, cause in (
                ((), "no version named"), (("shop@v1", "shop@v1"), "named twice"),
                (("shop",), "unexpected argument shop"), (("shop@v1", "--x"), "unexpected"),
                (("shop@v1", "--findings"), "needs a value"),
                (("shop@v1", "--findings=a", "--findings=b"), "given twice"),
                (("shop@v1", de, de), "two translations of shop@v1"),
                (("shop@v1", "--translation=cart@v1:de=x"), "which is not named"),
                (("shop@v1", "--translation=shop@v1:d_e=x"), "is no language tag"),
                (("shop@v1", "--translation=shop@v1"), "cannot read --translation")):
            with self.subTest(cause):
                self.assertIn(cause, self.page(*args, code=2))

    def test_links_are_not_followed(self):
        vdir = self.version()
        (vdir / "overview.md").rename(self.tmp / "o.md")
        os.symlink(self.tmp / "o.md", vdir / "overview.md")
        self.assertIn("overview.md: is a symlink", self.page("shop@v1", code=1))

    def test_five_large_versions(self):
        rules = "".join(f"- **SHP-{i:03}** {'word ' * 60}`SHP-001`.\n" for i in range(1, 101))
        for n in range(5):
            self.version(f"s{n}", rules=rules, journeys_md=VERIFICATION.replace(
                "`SHP-001`", "`SHP-001` to `SHP-100`"))
        start = time.monotonic()
        self.page(*(f"s{n}@v1" for n in range(5)))
        self.assertLess(time.monotonic() - start, 10)

    def test_crafted_text_takes_no_long_time(self):
        start = time.monotonic()
        for part in ("*", "_", "`a``", "[", "![", "](", "[a](", "# ", "|", "| ", "-", "> ", "\\",
                     " ", "- ", "**a ", "\n", "\t", "1. ", "`" * 3 + "\n", "<", "a|b\n-|-\n"):
            text = part * (60000 // len(part))
            for shown in (text, "a" + text + "a", f"| a |\n|{text}|"):
                standards.Writer(lambda _: None, lambda _: None).markdown(shown, 1)
                standards.requirement_blocks(shown)
                standards.level2_sections(shown)
                standards.tables(shown)
                standards.images_in(shown)
        writer = standards.Writer(lambda _: None, lambda _: None)
        runs = " ".join("`" * n for n in range(1, 700))
        wide = "|".join("a" * 3000) + "\n" + "|".join("-" * 3000) + "\n" + "a|\n" * 3000
        label = f"|{'x' * 60000}|b|\n|-|-|\n" + "a|b\n" * 3000
        for text in (runs, wide, label):   # F9 of the security test
            self.assertLess(len(writer.markdown(text, 1)), 3000000)
            standards.images_in(text)
        self.assertLess(time.monotonic() - start, 30)

    def test_command_in_the_repository(self):
        r = run(REPO / "scripts/standards.py", "spec-page", "standards-contract-review@v1",
                cwd=REPO)
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        self.assertTrue(r.stdout.startswith("<!DOCTYPE html>"))


class CatalogTest(unittest.TestCase):
    def test_values_are_those_of_the_file(self):
        """Each value that the reader cuts out of a catalog of this repository is
        the value that a TOML parser finds there."""
        def compare(tree, data, where):
            self.assertEqual(list(tree), list(data), where)
            for key, value in tree.items():
                if isinstance(value, dict):
                    compare(value, data[key], (*where, key))
                elif isinstance(value, list):
                    self.assertEqual(len(value), len(data[key]))
                    for a, b in zip(value, data[key]):
                        compare(a, b, (*where, key))
                else:
                    self.assertEqual(standards.load_toml(f"x = {value}")["x"], data[key], where)

        files = sorted(REPO.glob("docs/specs/*/v*/interfaces.toml"))
        self.assertTrue(files)
        for path in files:
            text = path.read_text(encoding="utf-8")
            compare(standards.toml_tree(text), standards.load_toml(text), (path,))

    def test_difficult_toml(self):
        text = ('a = 1 # one\n"b.c".d = """x # ]\n"y"""" # end\n[t]\n# c\nl = [ # in\n 1,\n 2 ]\n'
                "[t.u]\nv = '#'\n[[t.w]]\nid = \"p\"\n[t.w.x]\ny = { z = \"}\" }\n")
        self.assertEqual(standards.toml_tree(text), {
            "a": "1", "b.c": {"d": '"""x # ]\n"y""""'},
            "t": {"l": "[ # in\n 1,\n 2 ]", "u": {"v": "'#'"},
                  "w": [{"id": '"p"', "x": {"y": '{ z = "}" }'}}]}})

    def html(self, name, text):
        return standards.catalog_html(name, text, standards.escaped)

    def test_tables(self):
        html = self.html("interfaces.toml", '[limits]\nn = 1\n[[cmd]]\nname = "a"\nx = "&"\n'
                                            "[[cmd]]\nx = 2\n[[cmd.arg]]\nid = 'k'\n")
        self.assertEqual(re.findall("<h4>(.*?)</h4>", html),
                         ["limits", "cmd", "cmd.arg", "interfaces.toml"])
        self.assertEqual(re.findall('<th scope="row">(.*?)</th>', html), ["n", "a", "2", "k"])
        self.assertIn('<b>x:</b> <code class="raw">&quot;&amp;&quot;</code>', html)

    def test_json(self):
        html = self.html("interfaces.json", '{"a": {"b": 1.50, "c": [{"id": "d", "e": {"f": 1}}]},'
                                            ' "g": [1, 2], "h": []}')
        self.assertEqual(re.findall("<h4>(.*?)</h4>", html),
                         ["a", "a.c", "g", "h", "interfaces.json"])
        self.assertIn('<code class="raw">1.50</code>', html)
        self.assertIn("{&quot;f&quot;: 1}", html)

    def test_only_the_source(self):
        for name, text in (("interfaces.yaml", "a: 1\n"), ("interfaces.toml", "a = \n"),
                           ("interfaces.json", "[1]"), ("interfaces.json", "[" * 100000)):
            html = self.html(name, text)
            self.assertNotIn("<table", html)
            self.assertIn("<pre", html)


class MarkdownTest(unittest.TestCase):
    def html(self, text):
        return standards.Writer(lambda _: None, lambda _: None).markdown(text, 0)

    def test_subset(self):
        for text, html in (
                ("a *b* **c `*`** _d_ e_f_g 2*3*4", "<p>a <em>b</em> <strong>c <code>*</code>"
                 "</strong> <em>d</em> e_f_g 2*3*4</p>"),
                ("- a\n  - b\n\n  c\n- d", "<ul><li><p>a</p><ul><li>b</li></ul><p>c</p></li>"
                 "<li>d</li></ul>"),
                ("3. a\nb\n4. c", '<ol start="3"><li>a\nb</li><li>c</li></ol>'),
                ("text\n2024. more", "<p>text\n2024. more</p>"),
                ("> a\n> - b", "<blockquote><p>a</p><ul><li>b</li></ul></blockquote>"),
                ("```x\n<a>\n\n```\nend", '<p class="tag">x</p><pre tabindex="0">&lt;a&gt;\n</pre><p>end</p>'),
                ("## A # b ##", "<h2>A # b</h2>"),
                ("<!-- c -->\n\n---\n\n[a][b]", "<p>&lt;!-- c --&gt;</p><p>---</p><p>[a][b]</p>"),
                (r"\*a\* \| [l](https://e.org)", '<p>*a* | <a href="https://e.org" '
                 'rel="noreferrer">l</a></p>')):
            with self.subTest(text):
                self.assertEqual(self.html(text), html)

    def test_table(self):
        html = self.html("| A | `b` |\n|:-:|---|\n| x \\| y | |\n| z |\nno")
        self.assertIn('<th scope="row">x | y</th><td data-l="b"></td>', html)
        self.assertTrue(html.endswith("</div><p>no</p>"))


if __name__ == "__main__":
    unittest.main()
