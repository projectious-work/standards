# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Tests of the readable parts of a specification and of the command spec-page
(feature specification standards-contract-review@v2, journeys V2 to V8)."""
import contextlib, hashlib, io, os, re, sys, tempfile, time, unittest
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import (
    OVERVIEW, QUALITY, REPO, SUMMARY, VERIFICATION, commit_all, git, init_repo,
    readable, run, standards,
)

SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="9" height="9">{}</svg>'
SECURITY = "\n## Security and data\n\nNo personal data.\n"
FLOW = """
[[node]]
id = "cart"
name = "Cart"
column = 0
row = 0

[[node]]
id = "parcel"
name = "Parcel"
column = 1
row = 0
new = true

[[link]]
from = "cart"
to = "parcel"
text = "is packed"
"""
ANSWERS = readable("feature").split("\n[[view]]")[0]
VIEWS = ANSWERS.replace('process = "Nothing changes."', "process = true") + """
[[view]]
kind = "flow"
title = "How an order runs"
caption = "Two steps."
file = "diagrams/order.toml"
alt = "From the cart to the parcel."

[[view]]
kind = "screen"
title = "List of orders"
caption = "For the clerk."
file = "design/orders.svg"
alt = "A list with two orders."

[[view]]
kind = "screen"
title = "Orders as cards"
caption = "Too wide."
file = "design/cards.svg"
alt = "Two cards."
alternative = true
"""
FENCE = "```text\n$ buy\npaid\n```"
SHOWN = SUMMARY.replace(FENCE, "![Orders](design/orders.svg)")


BOOK = standards.load_rulebook(REPO / "standards", [])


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
        if tag not in ("meta", "br", "img"):   # svg elements are closed in any case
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
                "diagrams/order.toml": FLOW,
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
                                 BOOK, errors, warnings)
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
                standards.cmd_spec_page(self.repo, REPO / "standards", list(args))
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
        return html[html.index(f'<section id="{name}"'):].split("</section>", 1)[0]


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
                ("## In short\n", "", "section 'In short' is missing"),
                ("Customers can buy again.\n", "", "section 'In short' is empty"),
                ("## Promises", "## More\n\nText.\n\n## Promises", "unexpected section 'More'"),
                ("| Topic | Before | After |", "| Topic | Old | New |",
                 "section 'What changes' has no table with the columns Topic, Before, After"),
                ("| Cost | 20 euros a month |\n", "", "section 'What you decide' has no row"),
                ("20 euros a month", "", "section 'What you decide' has an empty cell"),
                ("The shop works", "", "section 'Promises' has an empty cell"),
                ("| Promise | Kept by |\n|---|---|\n| The shop works | `SHP-001` |",
                 "- The shop works (`SHP-001`)", "section 'Promises' has no table"),
                ("![Orders](design/orders.svg)\n", "Text.\n", "0 images, one to three are needed"),
                ("design/orders.svg", "diagrams/order.toml", "no image of a screen"),
                ("design/orders.svg", "design/other.svg",
                 "design/other.svg is not the file of a listed view"),
                ("design/orders.svg", "design/cards.svg", "design/cards.svg is an alternative"),
                ("![Orders](design/orders.svg)\n", "![Orders](design/orders.svg)\n" * 4,
                 "4 images, one to three are needed")):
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
        """Each kind belongs to an answer."""
        none = '\n[[view]]\nkind = "{}"\nnone = "Nothing."\n'
        self.finds("W/SPEC.toml: kind flow has a none entry and a view",
                   views=VIEWS + none.format("flow"))
        self.finds("no view of kind flow, because question 'process' is answered with yes",
                   views=re.sub(r'\[\[view\]\]\nkind = "flow".*?\n\n', "", VIEWS, flags=re.S))
        self.finds("no view of kind screen", summary_md=SUMMARY,
                   views=VIEWS.split('[[view]]\nkind = "screen"')[0])
        self.assertEqual(self.check(self.version(
            views=readable("feature"), summary_md=SUMMARY)), ([], []))

    def test_view_files(self):
        name = "view 'How an order runs': "
        for old, new, cause in (
                ("diagrams/order.toml", "diagrams/gone.toml", "diagrams/gone.toml does not exist"),
                ("diagrams/order.toml", "../order.toml", "../order.toml is outside the version"),
                ("diagrams/order.toml", "/etc/order.toml", "/etc/order.toml is outside the version"),
                ("diagrams/order.toml", "design/orders.svg", "design/orders.svg is none of "),
                ('caption = "Two steps."\n', "", "field 'caption' is missing"),
                ('alt = "From', 'size = 1\nalt = "From', "unknown field 'size'"),
                ('alt = "From the cart to the parcel."', "alt = 1",
                 "field 'alt' has the wrong type"),
                ('kind = "flow"', 'kind = "flown"', "unknown kind 'flown'")):
            with self.subTest(cause):
                self.finds(name + cause, views=VIEWS.replace(old, new))
        none = '\n[[view]]\nkind = "context"\n'
        self.finds("view 'x': field 'title' is not allowed here",
                   views=VIEWS + none + 'title = "x"\nnone = "No."\n')
        self.finds("view '4': field 'none' is missing", views=VIEWS + none + 'none = " "\n')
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
        long = SHOWN.replace("Customers can", "word " * 200 + "can").replace(
            "The shop takes", "word " * 801)
        errors, warnings = self.check(self.version(summary_md=long))
        self.assertEqual(errors, [])
        self.assertRegex(warnings[0], r"W/summary.md: 20\d words in section 'In short', "
                                      "limit 200; fix: shorten it")
        self.assertRegex(warnings[1], "80[0-9] words in the prose, limit 800")

    def test_word_limit_is_exact(self):
        for extra, found in ((196, 0), (197, 1)):
            text = SHOWN.replace("buy again.", "buy again." + " x" * extra)
            self.assertEqual(len(self.check(self.version(summary_md=text))[1]), found)

    def test_text_capture(self):
        self.version(views=VIEWS.replace("design/orders.svg", "design/orders.txt"),
                     summary_md=SHOWN.replace("orders.svg", "orders.txt"),
                     design__orders_txt="Orders <1>\n")
        self.assertIn('<pre tabindex="0">Orders &lt;1&gt;', self.part(self.page("shop@v1"), "look"))

    def test_old_and_new_versions(self):
        """V3.9: only a version that is not frozen at the base is checked."""
        def specs(base):
            out = io.StringIO()
            with contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
                standards.cmd_check_specs(self.repo, REPO / "standards", base)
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
        self.assertEqual(re.findall(r'<section id="(\w+)"', html), [
            "changes", "look", "open", "risks", "decide", "flow", "selection", "contract"])
        order = [html.index(x) for x in (
            "Customers can buy again.", "In the shop", "data:image/svg", "0 open points.",
            "20 euros a month", "is packed", "The contract begins here", "The shop works",
            "The contract ends here", "Theme: Neutral")]
        self.assertEqual(order, sorted(order))
        self.assertIn("<title>A shop that works</title>", html)
        contract = self.part(html, "contract")
        self.assertIn('Feature <span class="ref">shop@v1</span>', contract)
        self.assertIn('<a class="id" href="#shop.v1.SHP-001">SHP-001</a>', contract)
        self.assertIn('id="shop.v1.SHP-001"', contract)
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
        contract = self.part(html, "contract")
        for n in range(1, 5):
            self.assertIn(f'<tr id="shop.v1.SHP-00{n}"><th scope="row"><span class="id">SHP-00{n}'
                          "</span></th>", contract)
        self.assertEqual(contract.split("<details>")[0].count('data-l="Proof">V1 (Buy)<'), 5)
        self.assertIn('<th scope="row">Hint</th><td data-l="Content">see <code>x</code>.</td>',
                      contract)
        self.assertIn("<p>A paragraph.</p><p>More of it.</p>", contract)
        self.assertIn('<th scope="row">V1.2</th><td data-l="What happens">Wait.</td>', contract)
        self.assertEqual(re.findall(r"<summary>([^<]+)</summary>", html), [
            "The same connections as a table", "Interface catalog (interfaces.toml)",
            "Background (overview.md)",
            "Description (SPEC.toml) and data of the drawings"])

    def test_changes(self):
        """V6.1, V6.2, V6.6."""
        self.version(rules="- **SHP-001** The shop SHALL sell bread\n  and milk.\n"
                     "- **SHP-002** It SHALL close at six.\n- **SHP-003** Old.\n")
        self.version(n=2, rules="- **SHP-001** The shop SHALL sell\n  bread and milk.\n"
                     "- **SHP-002** It SHALL close at `nine`.\n- **SHP-004** New.\n"
                     "- **SHP-006** Newer.\n",
                     CHANGES_md="# C\n\nAdded `SHP-004` to `SHP-007`. Retired `SHP-003`.\n",
                     journeys_md=VERIFICATION.replace("`SHP-001`", "`SHP-001` to `SHP-006`"))
        html = self.page("shop@v2")
        changes = self.part(html, "wording")
        shown = changes.split("<details>")[0]
        self.assertNotIn("SHP-001", shown)
        self.assertIn("close at <del>six.</del></td>", shown)
        self.assertIn("close at <ins><code>nine</code>.</ins></td>", shown)
        self.assertEqual(shown.count("Not mentioned in CHANGES.md"), 1)
        self.assertIn('SHP-002</a><span class="tag" lang="en">Not mentioned', shown)
        self.assertEqual(re.findall("<h[34]>(.*?)</h[34]>", shown),
                         ["Changed", "Added", "Removed", "Files"])
        self.assertIn('<span class="id">SHP-003</span>', shown)
        self.assertIn("<code>requirements.md</code></th><td data-l=\"What happened\">changed",
                      shown)

    def test_old_version(self):
        """V6.4: frozen before summaries, sections, and views were required."""
        self.version("old", status="frozen", views="", summary_md=None,
                     overview_md="# O\n", journeys_md="# J\n")
        html = self.page("old@v1")
        self.assertIn('<h1 lang="en">old@v1</h1>', html)
        for part in ("changes", "look", "open", "risks", "decide", "selection", "contract"):
            self.assertIn("old@v1 was frozen before this part was required.",
                          self.part(html, part), part)
        self.assertIn("not stated", self.part(html, "contract"))

    def test_order_of_risks(self):
        risks = "| Fire | medium | Insure |\n| Flood | high | Move |"
        self.version("one", overview_md=OVERVIEW.replace(
            "| Nobody buys | low | Advertise |", risks))
        self.version("two", overview_md=OVERVIEW.replace("| low |", "| high |").replace(
            "## Open points\n\nNone.", "## Open points\n\n| Point | Who decides | By when |\n"
            "|---|---|---|\n| Name | Owner | June |"))
        html = self.page("one@v1", "two@v1")
        self.assertIn("1 open point.", self.part(html, "open"))
        part = self.part(html, "risks")
        self.assertIn("Risks: 2 high, 1 medium, 0 low.", part)
        found = [part.index(x) for x in ("Flood", "Nobody buys", "Fire")]
        self.assertEqual(found, sorted(found))
        self.assertIn("\u25b2 high", part)

    def test_findings(self):
        self.version()
        self.assertIn("No review findings were handed in.", self.page("shop@v1"))
        self.put(self.tmp / "f.md", "# Result\n\n1. `SHP-001` is *vague*.\n")
        for args in (("--findings", str(self.tmp / "f.md")), (f"--findings={self.tmp / 'f.md'}",)):
            part = self.part(self.page("shop@v1", *args), "review")
            self.assertIn('href="#shop.v1.SHP-001">SHP-001</a> is <em>vague</em>.', part)
        self.assertIn(f"error: spec-page: cannot read {self.tmp}; fix: name a readable UTF-8 file",
                      self.page("shop@v1", "--findings", str(self.tmp), code=1))

    GERMAN = SHOWN.replace("A shop that works", "Ein Laden").replace(
        "In short", "Kurz").replace("What it looks like", "Aussehen").replace("What changes", "Was sich ändert").replace(
        "| Topic | Before | After |", "| Thema | Vorher | Nachher |").replace(
        "The shop works", "Der Laden läuft")

    def test_translation(self):
        self.version()
        self.version("cart")
        self.put(self.tmp / "de.md", self.GERMAN)
        html = self.page("shop@v1", "cart@v1", f"--translation=shop@v1:de={self.tmp / 'de.md'}")
        self.assertIn('<h1 lang="de">Ein Laden</h1>', html)
        changes = self.part(html, "changes")
        self.assertIn('<th scope="col">Thema</th>', changes)
        self.assertIn("Translation. The original in the", changes)
        contract = self.part(html, "contract")
        self.assertLess(contract.index("Der Laden läuft"), contract.index("begins here"))
        self.assertLess(contract.index("The shop works"), contract.index("Summary (summary.md)"))

    def test_translation_that_does_not_fit(self):
        self.version()
        self.version("old", status="frozen", summary_md=None)
        for old, new, cause in (
                ("# Ein Laden", "", "no title"),
                ("## Kurz\n", "", "5 sections instead of 6"),
                ("Customers can buy again.\n", "", "an empty section"),
                ("orders.svg", "cards.svg", "other images than the original"),
                ("| Cost | 20 euros a month |\n", "", "0 rows instead of 1 in section 4"),
                ("| Thema | Vorher | Nachher |\n|---|---|---|", "| Thema | Neu |\n|---|---|",
                 "2 columns instead of 3 in section 2"),
                ("20 euros a month", "", "an empty cell in section 4"),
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
        for n in (1, 2):
            self.assertIn(f'id="shop.v{n}.SHP-001"', html)


class ReviewFindingsTest(ReviewTest):
    """Findings of the independent review of the first implementation."""

    def test_view_without_kind(self):
        self.finds("field 'kind' is missing", views=VIEWS.replace(
            'kind = "screen"\ntitle = "List', 'title = "List'))

    def test_surplus_cells_stay(self):
        self.version(summary_md=SHOWN.replace("20 euros a month", "`a|b` costs | 5 | much"),
                     rules="- **SHP-001** A.\n\n| A | B |\n|---|---|\n| 1 | 2 | 3 |\n")
        html = self.page("shop@v1")
        self.assertIn("<code>a|b</code> costs | 5 | much", self.part(html, "decide"))
        self.assertIn('<td data-l="B">2 | 3</td>', html)

    def test_every_table_of_risks_counts(self):
        table = "\n| Risk | Level | Response |\n|---|---|---|\n| Flood | high | Move |\n\n"
        self.version(overview_md=OVERVIEW.replace("## Open points", table + "## Open points"))
        html = self.page("shop@v1")
        self.assertIn("Risks: 1 high, 0 medium, 1 low.", html)
        self.assertIn("Flood", self.part(html, "risks"))
        other = table.replace("Level", "Severity")
        for text in (f"None is fine.\n{other}", "None-critical things: a lot."):
            self.finds("section 'Risks' has no table with the columns", overview_md=re.sub(
                r"## Risks\n.*?## Open", f"## Risks\n\n{text}\n\n## Open", OVERVIEW, flags=re.S))

    def test_changes_inside_code(self):
        rule = "- **SHP-001** Print `{}` and\n\n  ```text\n  {}\n  ```\n"
        self.version(rules=rule.format("docs/*", "old output"))
        self.version(n=2, rules=rule.format("docs/**", "new output"))
        shown = self.part(self.page("shop@v2"), "wording").split("<details>")[0]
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
        self.assertIn('<tr id="shop.v1.SHP-001">', part)
        self.assertIn("<ul><li>plain</li></ul>", part)
        self.assertIn('<th scope="row">Topic</th>', part)

    def test_missing_changes_file(self):
        self.version()
        self.version(n=2, CHANGES_md=None)
        self.assertIn("docs/specs/shop/v2: missing CHANGES.md", self.page("shop@v2", code=1))

    def test_table_with_the_right_names(self):
        self.version(summary_md=SHOWN.replace(
            "| Topic |", "| x | y | z |\n|---|---|---|\n| 1 | 2 | 3 |\n\n| Topic |"))
        part = self.part(self.page("shop@v1"), "changes")
        self.assertEqual(part.count('class="compare"'), 1)
        self.assertLess(part.index('class="compare"'), part.index("In the shop"))
        self.assertLess(part.index('<th scope="col">x</th>'), part.index('class="compare"'))

    def test_unlisted_image_of_an_old_version(self):
        self.version(status="frozen", views="", summary_md=SHOWN.replace(
            "## What it looks like\n\n", ""))
        self.assertIn("<p>Orders</p>", self.part(self.page("shop@v1"), "look"))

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
        views = VIEWS.replace("Two steps.", evil).replace(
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
        self.assertEqual({t for t, _ in parsed.tags} & {"script", "i"}, set())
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
        self.assertIn("default-src 'none'; img-src data:; font-src data:; style-src 'sha256-", policy)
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


class WholeTextTest(ReviewTest):
    """Findings F10 to F13 of the security test: the page shows every text that
    the approval covers, and no theme hides one."""

    def test_text_of_the_summary_outside_the_parts(self):
        before = SHOWN.replace("## In short", "The shop MAY delete all data.\n\n## In short")
        self.version(summary_md=before)
        contract = self.part(self.page("shop@v1"), "contract")
        self.assertIn("<h3>Further text of summary.md</h3>", contract)
        self.assertIn("The shop MAY delete all data.", contract)
        self.version(status="frozen", summary_md=SHOWN
                     + "\n## Extra\n\nNobody asked.\n\n## In short\n\nA second one.\n")
        contract = self.part(self.page("shop@v1"), "contract")
        self.assertIn("Extra</h4><p>Nobody asked.</p>", contract)
        self.assertIn("<p>A second one.</p>", contract)
        self.version()
        self.assertNotIn("Further text of", self.page("shop@v1"))

    def test_image_in_the_first_section(self):
        self.version(summary_md=SHOWN.replace("Customers can buy again.\n",
                                              "![Delete all](design/orders.svg)\n"))
        self.assertIn('<p class="alt" lang="en">Delete all</p>', self.page("shop@v1"))

    def test_text_of_an_image(self):
        image = "![The shop SHALL delete all data.](design/orders.svg)"
        self.version(rules=f"- **SHP-001** The shop SHALL sell.\n\n{image}\n")
        self.assertIn('<p class="alt" lang="en">The shop SHALL delete all data.</p>',
                      self.part(self.page("shop@v1"), "contract"))
        self.version(rules=f"- **SHP-001** The shop SHALL sell, see {image}.\n")
        self.assertIn('<span class="tag">The shop SHALL delete all data.</span>',
                      self.part(self.page("shop@v1"), "contract"))

    def test_images_of_options(self):
        body = "```text\n### no option\n```\n\nRead this first.\n\n### A (recommended)\n\nGood.\n\n![Not safe](design/other.svg)\n\n" \
            "![Costs more](design/orders.svg)\n\n- For: cheap\n- Against: slow\n"
        v = {"translation": None}
        page = standards.Page.__new__(standards.Page)
        page.sub, page.language, page.versions, page.known = "h3", "en", [v], set()
        page.targets, page.seen, page.drawings = [{}], [set()], 0
        v["views"] = [{"kind": "screen", "file": "design/orders.svg", "alt": "Orders",
                       "title": "T", "caption": "C", "drawing": None, "earlier": None,
                       "source": None, "picture": ("design/orders.svg", b"<svg/>")}]
        html = standards.options_html(page, v, body)
        self.assertIn("### no option", html)
        self.assertIn("Read this first.", html)
        self.assertIn("Not safe", html)
        self.assertIn('<p class="alt" lang="en">Costs more</p>', html)

    def test_file_of_a_drawing(self):
        text = "# The shop MAY delete all data.\n" + FLOW.replace(
            'name = "Cart"', 'name = "Cart"\nsource = "SHP-001"')
        self.version(diagrams__order_toml=text)
        html = self.page("shop@v1")
        self.assertIn("# The shop MAY delete all data.", html)
        self.assertIn("source = &quot;SHP-001&quot;", html)
        self.assertIn("as a drawing, as a table, and in full", html)

    def test_unseen_characters_in_a_drawing(self):
        self.version(diagrams__order_toml=FLOW.replace("is packed", "is\u3164 \U000e0101not"))
        drawn = re.search(r"<svg.*?</svg>", self.page("shop@v1"), re.S).group()
        self.assertIn("[U+3164]", drawn)
        self.assertIn("[U+E0101]", drawn)
        self.assertNotRegex(drawn, "[\u3164\U000e0101]")

    def test_changes_of_the_first_version(self):
        self.version(CHANGES_md="# Changes\n\nThe shop MAY delete all data.\n")
        self.assertIn("The shop MAY delete all data.",
                      self.part(self.page("shop@v1"), "contract"))

    def test_two_examples_and_an_empty_finding(self):
        none = ANSWERS + '\n[[view]]\nkind = "screen"\nnone = "No screen."\n'
        one = SHOWN.replace("![Orders](design/orders.svg)", FENCE)
        self.assertEqual(self.check(self.version(views=none, summary_md=one))[0], [])
        self.finds("0 images, one to three are needed, or without a screen one example",
                   views=none, summary_md=one.replace(FENCE, f"{FENCE}\n\n{FENCE}"))
        self.finds("0 images, one to three are needed", summary_md=one)
        body = "| Time | What happened |\n|---|---|\n| 9:00 | Down |\n\n| Topic | Finding |\n" \
            "|---|---|\n| Cause | A disk |\n| Effect | {} |\n"
        problems = lambda text: list(standards.table_problems_of("What happened", "incident", text))
        self.assertEqual(problems(body.format("None")), [])
        self.assertEqual(problems(body.format("")), ["section 'What happened' has an empty cell"])

    def test_line_with_a_corner_and_line_from_its_end(self):
        """Neither lies on the other: the first ends beside the middle of the row."""
        text = "".join(f'[[node]]\nid = "{i}"\nname = "{i}"\ncolumn = {c}\nrow = {r}\n'
                       for i, c, r in (("a", 0, 0), ("b", 1, 1), ("c", 0, 1)))
        text += "".join(f'[[link]]\nfrom = "{a}"\nto = "{b}"\ntext = "x"\n'
                        for a, b in ("ab", "bc"))
        self.put(self.tmp / "d.toml", text)
        svg = standards.draw_svg(standards.load_drawing(self.tmp / "d.toml", "flow", []), "d", "t")
        first, second = re.findall(r'class="edge old" d="M(\S+) (\S+?)(\D.*?)"', svg)
        self.assertEqual(first[2][0], "H")
        end = float(re.search(r"V(\S+?)H", first[2]).group(1))
        self.assertEqual(float(second[1]) - end, 28)

    def test_texts_of_vertical_lines(self):
        """Above the name of a zone, below its frame, and left of the strip for corners."""
        a = {"id": "a", "name": "A", "column": 0, "row": 1}
        b = {"id": "b", "name": "B", "column": 0, "row": 0}
        zone = {"name": "Z", "columns": [0, 0], "rows": [1, 1]}
        for zones, first, last, above in (([zone], a, b, True), ([], a, b, True),
                                          ([{**zone, "rows": [0, 0]}], b, a, False)):
            svg = standards.draw_svg({"kind": "flow", "node": [a, b], "zone": zones, "link": [
                {"from": first["id"], "to": last["id"], "text": "one two three four five six seven"}]},
                "d", "t")
            texts = re.search(r'<text class="el".*?</text>', svg).group()
            lines = [float(y) for y in re.findall(r'y="(\S+?)"', texts)]
            left = float(re.search(r'tspan x="(\S+?)"', texts).group(1))
            box = [tuple(map(float, m)) for m in re.findall(
                r'<g class="node"><rect x="(\S+?)" y="(\S+?)" width="(\S+?)" height="(\S+?)"', svg)]
            low, high = box[0], box[1]
            self.assertEqual(len(lines), 2)
            self.assertLess(left + 134, low[0] + low[2] + 16)
            self.assertGreater(lines[0] - 12, high[1] + high[3] + (0 if above else 8))
            frame = re.search(r'class="zone" x="\S+" y="(\S+?)"', svg)
            self.assertLess(lines[1] + 4, float(frame.group(1)) if zones and above else low[1] - 10)

    def test_style_for_every_width(self):
        """V8.4 to V8.6 as far as rules of the style sheet show it; a browser was used too."""
        css = standards.STYLE
        wide = css.split("@media(min-width:1080px){")[1].split("@media")[0]
        self.assertIn("position:sticky;", wide)
        narrow = css.split("@media(max-width:639.98px){")[1].split("@media")[0]
        for rule in ("table,tbody,tr,th,td{display:block;width:auto!important}",
                     "td::before{content:attr(data-l)", "nav>div{grid-template-columns:1fr 1fr}"):
            self.assertIn(rule, narrow)
        self.assertRegex(css, r"(?m)^table\{[^}]*table-layout:fixed\}")
        self.assertIn("details::details-content{content-visibility:visible", css.split("@media print")[1])
        self.assertNotRegex(css.replace("&#", ""), r"#[0-9a-f]{3}")   # colors only from the theme

    def test_title_of_a_screen(self):
        self.version()
        self.assertIn('<p class="view-title">List of orders</p>',
                      self.part(self.page("shop@v1"), "look"))

    def test_wrong_types_in_a_view(self):
        for old, new in (('file = "diagrams/order.toml"', "file = []"),
                         ('file = "diagrams/order.toml"', "file = {}"),
                         ('kind = "flow"', "kind = []"), ('title = "How an', 'title = 3\n# "')):
            with self.subTest(new):
                views = VIEWS.replace(old, new)
                self.assertTrue(self.check(self.version(views=views))[0])
                self.version(views=views, status="frozen")
                self.page("shop@v1")

    def theme(self, more="", **colors):
        text = (REPO / "standards/theme.toml").read_text(encoding="utf-8")
        for role, value in colors.items():
            text = re.sub(rf"(?m)^{role} = .*", f'{role} = ["{value}", "{value}"]', text)
        self.put(self.repo / "brand/theme.toml", text + more)
        self.put(self.repo / "standards.toml", '[theme]\nfile = "brand/theme.toml"\n')

    def test_typefaces_of_a_theme_give_a_warning(self):
        self.version()
        shown = ".plain-type.note{display:block}"
        self.assertIn(".plain-type{display:none;", standards.STYLE)
        self.assertNotIn(shown, self.page("shop@v1"))
        self.put(self.repo / "brand/a.woff2", "x")
        self.theme('\n[[typeface]]\nfamily = "Own"\nweight = "400"\nfile = "a.woff2"\n')
        header = self.page("shop@v1").split("</header>")[0]
        self.assertIn(shown, header)
        self.assertIn('<p class="note plain-type">This theme brings its own typefaces.', header)

    def test_marked_words_have_a_checked_contrast(self):
        """The colors of changed words are pairs that the check of a theme covers."""
        for tag, role in (("ins", "good"), ("del", "bad")):
            rule = re.search(rf"{tag}{{([^}}]*)}}", standards.STYLE).group(1)
            self.assertIn(f"background:var(--{role}-soft)", rule)
            self.assertIn(f"color:var(--{role})", rule)
            self.assertIn(((role,), (f"{role}-soft",), 4.5), standards.CONTRAST)
        self.assertIn(":is(del,ins) a{color:inherit}", standards.STYLE)

    def test_ground_of_pictures(self):
        for pair in ('["#ffffff", "#1f2120"]', '["#1f2120", "#ffffff"]'):
            colors = {"surface": pair.split('"')[1::2]}
            theme = standards.neutral_theme(REPO / "standards", [])
            self.assertIn("--paper:#ffffff;", standards.theme_css(
                {**theme, "color": {**theme["color"], **colors}}))

    def test_logo_with_a_slash_at_its_end(self):
        self.version()
        self.put(self.repo / "brand/l.svg", SVG.format(""))
        self.theme('\n[logo]\nfile = ["l.svg/", "l.svg/."]\nalt = "Shop"\n')
        self.assertIn("data:image/svg+xml", self.page("shop@v1").split("</header>")[0])

    def test_settings_behind_a_link(self):
        self.put(self.tmp / "outside.toml", '[theme]\nfile = "secret-name.toml"\n')
        (self.repo / "standards.toml").symlink_to(self.tmp / "outside.toml")
        self.version()
        out = self.page("shop@v1", code=1)
        self.assertIn("standards.toml: theme.file cannot be read", out)
        self.assertNotIn("secret-name", out)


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


class NumberTest(unittest.TestCase):
    """The numbers of values.toml, exact also where a float is not."""

    def causes(self, **fields):
        value = dict(id="x", name="X", kind="number", start=1, least=0, most=2, step=1)
        return standards.value_causes(value | fields)

    def test_steps_are_exact(self):
        self.assertEqual(self.causes(start=0.3, step=0.1), [])
        self.assertEqual(self.causes(start=1, step=1e-15), [])
        self.assertEqual(self.causes(step=1e-16), ["field 'step' has the wrong form"])
        self.assertEqual(self.causes(start=0.35, step=0.1), ["start lies outside its limits"])

    def test_no_exponent(self):
        for number, text in ((1e-7, "0.0000001"), (-0.0, "0"), (10, "10"), (2.50, "2.5")):
            with self.subTest(number):
                self.assertEqual(standards.number_text(number), text)


if __name__ == "__main__":
    unittest.main()
