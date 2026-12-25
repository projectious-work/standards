# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Acceptance tests of standards-contract-review@v1, journeys V1 to V5.

The tests know only the frozen contract. They write specification versions into a
temporary copy of the repository and run `check-specs` and `spec-page` as a subprocess.
Steps that need a browser, a printer, or a person are not covered here.
"""
import base64, hashlib, html.parser, json, os, re, shutil, subprocess, sys, tempfile
import time, unittest, urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import GIT_ENV, commit_all, copy_repo, git, run

PARTS = {
    "summary": "Summary", "risks": "Risks and open points", "findings": "Review findings",
    "prose": "The contract in prose", "views": "Diagrams and screens",
    "changes": "What changed", "tests": "How it is tested", "contract": "Full contract"}
HEADS = ("In short", "What changes", "To approve", "Promises", "The contract in prose")
COLUMNS = (("Topic", "Before", "After"), ("Point", "What it means"), ("Promise", "Kept by"))
GERMAN_HEADS = ("Kurz gesagt", "Was sich ändert", "Zur Freigabe", "Zusagen", "Als Text")
GERMAN_COLUMNS = (("Thema", "Vorher", "Nachher"), ("Punkt", "Bedeutung"),
                  ("Zusage", "Gehalten durch"))
TRANSLATED = "Translation. The original in the full contract applies."
UNLISTED = "Not mentioned in CHANGES.md"
NO_IMAGE = "No current drawing of this diagram. Its source:"
NO_FINDINGS = "No review findings were handed in."

# finding: file (with the line where the message has one) and the text after "fix: "
FINDINGS = {
    "specs.summary": (r"summary\.md: ", "follow the format of summary.md"),
    "specs.promise": (r"summary\.md:{line}: ", "cite the requirement that keeps the promise"),
    "specs.sections": (r"{file}: ", "write the section, or say in one sentence why it does "
                                    "not apply"),
    "specs.verification": (r"journeys\.md: ", "name a method and a proof for each requirement"),
    "specs.views": (r"SPEC\.toml: ", "list a view, or one entry with none and the reason"),
    "specs.view-file": (r"SPEC\.toml: ", "correct the entry or the file")}

TOOL = {}  # filled by setUpModule: the repository, its commits


def setUpModule():
    """One copy of the repository, without its own specifications, for all tests."""
    tmp = tempfile.TemporaryDirectory()
    unittest.addModuleCleanup(tmp.cleanup)
    TOOL["tmp"] = Path(tmp.name)
    TOOL["repo"] = copy_repo(TOOL["tmp"] / "repo")
    TOOL["original"] = git(TOOL["repo"], "rev-parse", "HEAD").stdout.strip()
    shutil.rmtree(TOOL["repo"] / "docs/specs")
    commit_all(TOOL["repo"], "no specifications")
    TOOL["empty"] = git(TOOL["repo"], "rev-parse", "HEAD").stdout.strip()


# ---------- fixtures ----------

def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def table(columns, rows):
    lines = [columns, ["---"] * len(columns), *rows]
    return "".join("| " + " | ".join(line) + " |\n" for line in lines)


def svg(label, extra=""):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="40" height="20" '
            f'viewBox="0 0 40 20"><text y="12">{label}</text>{extra}</svg>\n')


def summary(title, short, changes, approve, promises, images, prose, heads=HEADS,
            columns=COLUMNS):
    """summary.md in the format `summary`; `images` stand in the second section."""
    shown = "".join(f"\n![{alt}]({path})\n" for alt, path in images)
    return (f"# {title}\n\n## {heads[0]}\n\n{short}\n\n## {heads[1]}\n\n"
            f"{table(columns[0], changes)}{shown}\n## {heads[2]}\n\n"
            f"{table(columns[1], approve)}\n## {heads[3]}\n\n{table(columns[2], promises)}\n"
            f"## {heads[4]}\n\n{prose}\n")


class Version:
    """A valid draft of a specification version that a test changes before writing it."""

    def __init__(self, slug="shop", kind="concept", prefix="SHO", n=1, basis=(), old=False):
        self.slug, self.kind, self.prefix, self.n = slug, kind, prefix, n
        self.basis, self.status = list(basis), 'status = "draft"'
        self.where = f"docs/specs/{slug}/v{n}"
        self.name = f"{slug}@v{n}"
        self.files, self.views = {}, []
        self.requirements = [
            (f"{prefix}-001", f"The {slug} SHALL accept an order."),
            (f"{prefix}-002", f"The {slug} SHALL show the state of an order.")]
        self.quality = [(f"{prefix}-003", f"Speed: {slug} SHALL answer within 2 seconds.")]
        self.files["interfaces.toml"] = (
            f"# Catalog of {slug}: a comment\n[[message]]\nid = \"{slug}.paid\"\n"
            "text = \"Paid <now>\"\nexit = 0\n\n[[message]]\nname = \"late\"\nexit = 1\n\n"
            "[operations]\nmode = \"direct\"\n\n[[operations.call]]\n"
            "verb = \"POST\"\nretries = 3\n")
        self.files["journeys.md"] = (
            f"# Journeys\n\n## J1 Pay in {slug}\n\n1. The buyer pays (`{prefix}-001`).\n"
            f"2. The buyer sees the state (`{prefix}-002`).\n")
        self.files["overview.md"] = f"# Overview of {slug}\n\nBackground of {slug}.\n"
        if old:
            return
        self.risks = [(f"Somebody guesses numbers of {slug}", "medium", "Long numbers")]
        self.points = []
        self.title = f"Orders in {slug} & more"
        self.short = f"Here you read what {slug} is about."
        self.changes = [("Payment", f"By letter to {slug}", "In the app")]
        self.approve = [("Cost", f"Each payment in {slug} costs a little.")]
        self.promises = [(f"Your order in {slug} is accepted.", f"`{prefix}-001`"),
                         ("You see its state.", f"`{prefix}-002`, `{prefix}-003`")]
        self.prose = f"A buyer uses {slug} and *knows* what happens."
        self.images = []
        self.verification = [(f"`{prefix}-001`", "test", "J1"),
                             (f"`{prefix}-002` to `{prefix}-003`", "test, inspection", "J1")]
        shown = {"concept": "context", "architecture": "sequence", "feature": "flow"}[kind]
        self.diagram(shown, "main", show=True)
        for other in {"concept": ["flow"],
                      "architecture": ["context", "container", "deployment", "network", "data"],
                      "feature": ["network", "data"]}[kind]:
            self.views.append({"kind": other, "none": f"No {other} because {slug} is small."})
        if kind == "feature":
            self.screen("orders", show=True)

    def diagram(self, kind, name, show=False, image=True, **more):
        """List a diagram with its source and, unless image is false, its drawing."""
        source = f"flowchart LR\n  {name} --> {self.slug}\n"
        self.files[f"diagrams/{name}.mmd"] = source
        view = {"kind": kind, "title": f"Diagram {name}", "file": f"diagrams/{name}.mmd",
                "alt": f"Text of {name} in {self.slug}."}
        if image:
            self.files[f"diagrams/{name}.svg"] = svg(name)
            view |= {"image": f"diagrams/{name}.svg", "source_sha256": sha(source)}
        self.views.append(view | more)
        if show:
            self.images.append((view["alt"], view["image"]))

    def screen(self, name, show=False, suffix="svg", content=None, **more):
        """List a screen design, which is its own image."""
        path = f"design/{name}.{suffix}"
        self.files[path] = svg(name) if content is None else content
        self.views.append({"kind": "screen", "title": f"Screen {name}", "file": path,
                           "alt": f"Picture of {name} in {self.slug}."} | more)
        if show:
            self.images.append((f"Picture of {name} in {self.slug}.", path))

    def view(self, title):
        return next(v for v in self.views if v.get("title") == title)

    def summary(self, **more):
        fields = dict(title=self.title, short=self.short, changes=self.changes,
                      approve=self.approve, promises=self.promises, images=self.images,
                      prose=self.prose)
        return summary(**{**fields, **more})

    def translation(self, **more):
        """A complete German translation of summary.md."""
        return self.summary(**{**dict(
            title=f"Bestellungen in {self.slug}", short=f"Hier geht es um {self.slug}: schön.",
            changes=[("Bezahlen", f"Per Brief an {self.slug}", "In der App")
                     for _ in self.changes],
            approve=[("Kosten", f"Jede Zahlung in {self.slug} kostet etwas.")
                     for _ in self.approve],
            promises=[(f"Zusage {i} von {self.slug}.", cited)
                      for i, (_, cited) in enumerate(self.promises, 1)],
            prose=f"Wer in {self.slug} kauft, weiß Bescheid.",
            heads=GERMAN_HEADS, columns=GERMAN_COLUMNS), **more})

    def build(self):
        """All files; a file that a test has set by hand stays as it is."""
        head = [f'slug = "{self.slug}"', f'kind = "{self.kind}"', f"version = {self.n}",
                self.status]
        if self.n > 1:
            head.append(f'supersedes = "{self.slug}@v{self.n - 1}"')
        head += [f"basis = {json.dumps(self.basis)}", 'roadmap = ["RM-31"]']
        for view in self.views:
            head += ["", "[[view]]"] + [
                f"{k} = {json.dumps(v, ensure_ascii=False)}" for k, v in view.items()]
        items = lambda pairs: "".join(f"- **{rid}** {text}\n" for rid, text in pairs)
        made = {"SPEC.toml": "\n".join(head) + "\n", "requirements.md": (
            f"# Requirements of {self.slug}\n\n## Behaviour\n\n{items(self.requirements)}\n"
            f"## Quality\n\n{items(self.quality)}\n## Security and data\n\n"
            f"- **Data:** {self.slug} stores nothing.\n- **Secrets:** none.\n")}
        if hasattr(self, "title"):
            made["summary.md"] = self.summary()
            made["journeys.md"] = self.files["journeys.md"] + "\n## Verification\n\n" + table(
                ("Requirements", "Method", "Proof"), self.verification)
            made["overview.md"] = self.files["overview.md"] + "".join(
                f"\n## {name}\n\n{text}\n" for name, text in (
                    ("Goal", "Buyers pay quickly."), ("Scope and non-goals", "No discounts."),
                    ("Success criteria", "Nine of ten buyers pay, seen in the log."),
                    ("Assumptions and dependencies", "Does not apply: nothing is assumed."),
                    ("Decisions and alternatives", "Letters were rejected."),
                    ("11. Risks", table(("Risk", "Level", "Response"), self.risks)
                     if self.risks else "None, because nothing can happen."),
                    ("Open points", table(("Point", "Who decides", "By when"), self.points)
                     if self.points else "None, because all is decided."),
                    ("Release and rollback", "Nobody has to do anything.")))
        return {**self.files, **made, **getattr(self, "by_hand", {})}

    def change(self, name, old, new):
        """Replace text of one finished file."""
        text = self.build()[name]
        assert old in text, (name, old)
        self.by_hand = {**getattr(self, "by_hand", {}), name: text.replace(old, new, 1)}
        return self

    def write(self, root, freeze=False):
        """Write the version; with freeze as SPL-032 and SPL-037 define it."""
        if freeze:
            self.status = 'status = "frozen"'
        place = Path(root) / self.where
        shutil.rmtree(place, ignore_errors=True)
        for name, content in self.build().items():
            path = place / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content if isinstance(content, bytes) else content.encode())
        if freeze:
            (place / "FREEZE.sha256").write_text(freeze_text(place))
        return place


def freeze_text(place):
    """FREEZE.sha256 in the format of `sha256sum`, sorted by path (SPL-032)."""
    names = sorted(p.relative_to(place).as_posix() for p in place.rglob("*")
                   if p.is_file() and p.name != "FREEZE.sha256")
    return "".join(f"{sha((place / name).read_bytes())}  {name}\n" for name in names)


def chain():
    """A concept, an architecture, and a feature that build on each other."""
    return (Version(), Version("core", "architecture", "COR", basis=["shop@v1"]),
            Version("pay", "feature", "PAY", basis=["core@v1"]))


# ---------- the page as a tree ----------

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source",
        "track", "wbr"}
INLINE = {"a", "abbr", "b", "bdi", "cite", "code", "del", "em", "i", "ins", "kbd", "mark", "q",
          "s", "samp", "small", "span", "strong", "sub", "sup", "u", "var", "wbr"}


class Node:
    def __init__(self, tag, attrs=(), parent=None):
        self.tag, self.attrs, self.parent, self.children = tag, dict(attrs), parent, []

    def walk(self):
        """This element and all below it, in the order of the document."""
        yield self
        for child in self.children:
            if isinstance(child, Node):
                yield from child.walk()

    def all(self, *tags):
        return [n for n in self.walk() if n.tag in tags]

    def raw(self, skip=()):
        out = []
        for child in self.children:
            if isinstance(child, str):
                out.append(child)
            elif child.tag not in ("script", "style", "head") and child.tag not in skip:
                gap = "" if child.tag in INLINE else " "
                out.append(gap + child.raw(skip) + gap)
        return "".join(out)

    def text(self, skip=()):
        return " ".join(self.raw(skip).split())

    def up(self):
        """This element and those around it, from the inside out."""
        node = self
        while node is not None:
            yield node
            node = node.parent

    def inside(self, tag):
        return next((n for n in self.up() if n.tag == tag), None)

    def lang(self):
        return next((n.attrs["lang"] for n in self.up() if n.attrs.get("lang")), None)

    def deepest(self, text):
        """The smallest element below this one that holds the text."""
        found = [n for n in self.walk() if text in n.text()]
        return found[-1] if found else None

    def cells(self):
        return [c.text() for c in self.children if isinstance(c, Node) and c.tag in ("td", "th")]


class Page(html.parser.HTMLParser):
    def __init__(self, data):
        super().__init__(convert_charrefs=True)
        self.source = data.decode("utf-8")
        self.root = self.here = Node("#document")
        self.feed(self.source)
        self.close()
        self.ids = {}
        for node in self.root.walk():
            if "id" in node.attrs:
                self.ids.setdefault(node.attrs["id"], []).append(node)

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.here)
        self.here.children.append(node)
        if tag not in VOID:
            self.here = node

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        node = self.here.inside(tag)
        if node is not None:
            self.here = node.parent

    def handle_data(self, data):
        self.here.children.append(data)

    def __getitem__(self, name):
        found = self.ids.get(name, [])
        if len(found) != 1:
            raise AssertionError(f"{len(found)} elements with the id {name!r}")
        return found[0]

    def css(self):
        return "".join("".join(n.children) for n in self.root.all("style"))


def tables(node, columns):
    """Tables below node that have a row with exactly these column names."""
    return [t for t in node.all("table")
            if list(columns) in [row.cells() for row in t.all("tr")]]


def rows(node, columns):
    """Cell texts of the rows with an entry in all tables with these columns."""
    return [row.cells() for t in tables(node, columns) for row in t.all("tr")
            if len(row.cells()) == len(columns) and row.cells() != list(columns)]


class Case(unittest.TestCase):
    """Each test starts with the repository without any specification."""

    def setUp(self):
        self.repo = TOOL["repo"]
        git(self.repo, "reset", "-q", "--hard", TOOL["empty"])
        git(self.repo, "clean", "-fdq")
        tags = git(self.repo, "tag", "-l", "spec/*").stdout.split()
        if tags:
            git(self.repo, "tag", "-d", *tags)

    def put(self, *versions, freeze=False):
        for version in versions:
            version.write(self.repo, freeze)
        return versions

    def file(self, name, content):
        """A file outside the repository, as --findings and --translation allow."""
        path = TOOL["tmp"] / name
        path.write_bytes(content if isinstance(content, bytes) else content.encode())
        return str(path)

    # check-specs

    def check(self, *args):
        return run(self.repo / "scripts/standards.py", "check-specs", *args, cwd=self.repo)

    def assertFinding(self, result, kind, version, detail, line="", file=""):
        """The message, word for word, on stdout, and exit 1; `detail` is a pattern."""
        place, fix = FINDINGS[kind]
        place = place.replace("{line}", str(line)).replace("{file}", re.escape(file))
        pattern = (rf"^error: {re.escape(version.where)}/{place}{detail}; "
                   rf"fix: {re.escape(fix)} \(SPL-\d{{3}}\)$")
        self.assertRegex(result.stdout, re.compile(pattern, re.M))
        self.assertEqual(result.returncode, 1, result.stdout)

    def assertClean(self, result, warnings=False):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("error:", result.stdout)
        if not warnings:
            self.assertEqual(result.stderr, "")

    # spec-page

    def tool(self, *args, env=None, script=None, cwd=None):
        return subprocess.run(
            [sys.executable, str(script or self.repo / "scripts/standards.py"), "spec-page",
             *args], cwd=cwd or self.repo, capture_output=True,
            env={**os.environ, **GIT_ENV, **(env or {})})

    def page(self, *args, **options):
        result = self.tool(*args, **options)
        self.assertEqual(result.returncode, 0, (result.stdout[:600], result.stderr[-600:]))
        return Page(result.stdout)

    def assertNoPage(self, result, message, code=1):
        """Exit status, message on stdout (STA catalog, rule of messages), and no page."""
        out = result.stdout.decode("utf-8")
        self.assertEqual(result.returncode, code, out + result.stderr.decode())
        self.assertNotRegex(out.lower(), r"<!doctype|<html")
        if message:
            self.assertIn(message, out.splitlines())

    def assertOrder(self, text, *wanted):
        """The texts occur in this order."""
        place = 0
        for part in wanted:
            found = text.find(part, place)
            self.assertGreaterEqual(found, 0, f"{part!r} is missing or too early in: {text}")
            place = found + len(part)


# ---------- V1 A person approves a change ----------

class ApprovalTest(Case):
    def test_one_page_with_all_parts_in_order(self):
        """V1.1, V1.2: STV-017, STV-021. Drafts of three kinds, one page."""
        self.put(*chain())
        page = self.page("shop@v1", "core@v1", "pay@v1")
        names = ["header", *PARTS]
        self.assertEqual([n.attrs["id"] for n in page.root.walk()
                          if n.attrs.get("id") in names], names)
        self.assertEqual([h.text() for h in page["header"].all("h1")], ["Orders in shop & more"])
        linked = {a.attrs.get("href") for a in page.root.all("a")}
        for part, heading in PARTS.items():
            headings = [n.text() for n in page[part].all("h1", "h2", "h3")]
            self.assertEqual(headings[:1], [heading], part)
            self.assertIn(f"#{part}", linked)
        self.assertEqual(next(iter(page.root.all("html"))).attrs.get("lang"), "en")

    def test_versions_keep_the_order_of_the_arguments(self):
        """V1.1: STV-017, STV-021. Each part follows the order given."""
        self.put(*chain())
        page = self.page("pay@v1", "shop@v1")
        self.assertEqual(page["header"].all("h1")[0].text(), "Orders in pay & more")
        self.assertOrder(page["prose"].text(), "A buyer uses pay", "A buyer uses shop")
        self.assertOrder(page["views"].text(), "Diagram main", "No data because pay",
                         "Text of main in shop.")
        self.assertOrder(page["tests"].text(), "Pay in pay", "Pay in shop")
        self.assertOrder(page["contract"].text(), "The pay SHALL accept", "The shop SHALL accept")
        self.assertNotIn("Orders in core", page.root.text())

    def test_one_summary_with_tables_grouped_by_version(self):
        """V1.2: STV-021. One table for each section, a group for each version."""
        self.put(*chain())
        part = self.page("shop@v1", "core@v1", "pay@v1")["summary"]
        self.assertOrder(part.text(), "Summary", "In short", "what shop is about",
                         "What changes", "To approve", "Promises", "what core is about",
                         "what pay is about")
        first = {0: "Payment", 1: "Cost", 2: "Your order in {} is accepted."}
        for i, columns in enumerate(COLUMNS):
            found = tables(part, columns)
            self.assertEqual(len(found), 1, columns)
            wanted = []
            for kind, slug in (("concept", "shop"), ("architecture", "core"),
                               ("feature", "pay")):
                wanted += [kind, f"{slug}@v1".lower(), first[i].format(slug).lower()]
            self.assertOrder(found[0].text().lower(), *wanted)
        self.assertEqual(len(rows(part, COLUMNS[2])), 6)

    def test_group_heading_also_for_one_version(self):
        """V1.2: STV-021. A single version has its group heading too."""
        self.put(Version())
        part = self.page("shop@v1")["summary"]
        for columns in COLUMNS:
            self.assertOrder(tables(part, columns)[0].text().lower(), "concept", "shop@v1")

    def test_images_of_the_summary_link_to_their_views(self):
        """V1.2: STV-021, STV-029. Each image is embedded and leads to the part views."""
        self.put(*chain())
        page = self.page("core@v1", "pay@v1")
        images = page["summary"].all("img")
        self.assertEqual([i.attrs.get("alt") for i in images],
                         ["Text of main in core.", "Text of main in pay.",
                          "Picture of orders in pay."])
        for image in images:
            link = image.inside("a")
            self.assertIsNotNone(link, image.attrs["alt"])
            target = page[link.attrs["href"].removeprefix("#")]
            self.assertIn(page["views"], list(target.up()))
            title = "Screen orders" if "Picture" in image.attrs["alt"] else "Diagram main"
            near = next(n for n in target.up() if n.text()).text()
            self.assertTrue(title in near or image.attrs["alt"] in near, near)
        kind, _, data = images[2].attrs["src"].partition(",")
        self.assertTrue(kind.startswith("data:image/svg+xml"), kind)
        data = base64.b64decode(data) if kind.endswith(";base64") else \
            urllib.parse.unquote_to_bytes(data)
        self.assertEqual(data.decode(), svg("orders"))

    def test_promise_leads_to_its_requirement(self):
        """V1.3: STV-024, STV-051. The definition stands in the contract, not in a fold."""
        self.put(*chain())
        page = self.page("shop@v1", "core@v1", "pay@v1")
        for rid, text in (("pay.PAY-001", "The pay SHALL accept an order."),
                          ("shop.SHO-002", "The shop SHALL show the state of an order.")):
            links = [a for a in page["summary"].all("a") if a.attrs.get("href") == f"#{rid}"]
            self.assertEqual([a.text() for a in links], [rid.split(".")[1]])
            target = page[rid]
            self.assertIn(page["contract"], list(target.up()))
            self.assertIsNone(target.inside("details"))
            self.assertIn(text, target.inside("tr").text())

    def test_every_citation_in_the_journeys_is_a_link(self):
        """V1.3: STV-024. A citation links to the definition that the page holds."""
        self.put(*chain())
        page = self.page("core@v1", "pay@v1")
        seen = 0
        for node in page["tests"].walk():
            for text in (c for c in node.children if isinstance(c, str)):
                for rid in re.findall(r"\b(?:PAY|COR)-\d{3}\b", text):
                    seen += 1
                    link = node.inside("a")
                    self.assertIsNotNone(link, f"{rid} in {text!r}")
                    slug = {"PAY": "pay", "COR": "core"}[rid[:3]]
                    self.assertEqual(link.attrs.get("href"), f"#{slug}.{rid}")
        self.assertGreaterEqual(seen, 10)

    def test_table_of_the_versions(self):
        """V1.2, V1.4: STV-020, STV-021. All fields and the fingerprint of each version."""
        old = Version("core", "architecture", "COR", basis=["shop@v1"])
        new = Version("core", "architecture", "COR", n=2, basis=["shop@v1"])
        new.files["CHANGES.md"] = "Changed files: none.\n"
        self.put(Version(), old, freeze=True)
        self.put(new)
        page = self.page("core@v2", "shop@v1")
        for name, fields in (
                ("core@v2", ("architecture", "draft", "core@v1", "shop@v1", "RM-31")),
                ("shop@v1", ("concept", "frozen", "RM-31"))):
            slug, n = name.split("@")
            place = self.repo / "docs/specs" / slug / n
            text = freeze_text(place)
            if "draft" in fields:
                spec = (place / "SPEC.toml").read_bytes()
                text = text.replace(sha(spec), sha(spec.replace(b'"draft"', b'"frozen"')))
            holder = page["summary"].deepest(sha(text))
            self.assertIsNotNone(holder, f"fingerprint of {name}")
            shown = holder.inside("table").text()
            for field in (slug, *fields):
                self.assertIn(field.lower(), shown.lower())

    def test_fingerprint_equals_the_later_freeze_file(self):
        """V1.4, V1.5: STV-015, STV-020. It survives the freeze and changes with one word."""
        version = Version()
        version.status = 'status = "draft"   # draft | frozen'
        self.put(version)
        prints = lambda: set(re.findall(r"\b[0-9a-f]{64}\b", self.page(
            "shop@v1")["summary"].text()))
        before = prints()
        place = version.write(self.repo, freeze=True)
        frozen = sha((place / "FREEZE.sha256").read_bytes())
        self.assertEqual(before, {frozen})
        self.assertEqual(prints(), {frozen})
        version.status = 'status = "draft"'
        version.requirements[0] = ("SHO-001", "The shop SHALL refuse an order.")
        self.put(version)
        after = prints()
        self.assertEqual(len(after), 1)
        self.assertNotEqual(after, before)

    def test_own_specifications_are_valid_and_give_a_page(self):
        """V1.1, V1.4, V2.9: STV-017, STV-020, STV-031. The versions that define this feature."""
        names = ("standards@v8", "standards-architecture@v9", "standards-contract-review@v1")
        places = ["docs/specs/" + name.replace("@", "/") for name in names]
        for name in names:
            git(self.repo, "checkout", "-q", TOOL["original"], "--",
                f"docs/specs/{name.split('@')[0]}")
        git(self.repo, "rm", "-rqf", "--", *places)
        commit_all(self.repo)
        git(self.repo, "checkout", "-q", TOOL["original"], "--", *places)
        result = self.check("--base", "HEAD")
        self.assertEqual([line for line in result.stdout.splitlines()
                          if line.startswith("error:") and any(p in line for p in places)], [])
        text = self.page(*names)["summary"].text()
        for place in places:
            self.assertIn(sha((self.repo / place / "FREEZE.sha256").read_bytes()), text)

    def test_page_in_a_repository_that_uses_the_standards(self):
        """V1.1: STV-017 in consumer mode. The installed tool makes the same page."""
        app = TOOL["tmp"] / "app"
        app.mkdir()
        self.addCleanup(shutil.rmtree, app)
        git(app, "init", "-q", "-b", "main")
        result = run(self.repo / "scripts/standards.py", "install", str(app),
                     "--allow-unreleased", cwd=self.repo)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        Version().write(app)
        page = self.page("shop@v1", script=app / ".standards/standards.py", cwd=app)
        self.assertIn("what shop is about", page["summary"].text())


# ---------- V2 A draft is incomplete ----------

class IncompleteDraftTest(Case):
    def feature(self):
        """A valid feature on a valid concept."""
        self.put(Version())
        return Version("pay", "feature", "PAY", basis=["shop@v1"])

    def assertCases(self, kind, make, cases, **options):
        """Apply each change to a new version and expect its finding."""
        for detail, change in cases:
            with self.subTest(finding=detail):
                version = make()
                change(version)
                self.put(version)
                self.assertFinding(self.check(), kind, version, detail, **options)

    def test_complete_drafts_have_no_finding(self):
        """V2: STV-031, STV-032. The versions that the other tests break are valid."""
        self.put(*chain())
        self.assertClean(self.check())

    def test_summary_file_and_its_sections(self):
        """V2.1: STV-001, STV-032."""
        def swapped(v):
            text = v.summary()
            a, b, c = (text.index(f"## {head}") for head in HEADS[2:])
            v.by_hand = {"summary.md": text[:a] + text[b:c] + text[a:b] + text[c:]}

        self.assertCases("specs.summary", Version, [
            ("no title", lambda v: v.change("summary.md", f"# {v.title}\n", "")),
            ("section '## To approve' is missing", lambda v: v.change(
                "summary.md", "## To approve\n\n" + table(COLUMNS[1], v.approve), "")),
            ("section '## In short' is empty", lambda v: v.change(
                "summary.md", v.short + "\n", "")),
            ("section '## (To approve|Promises)' is in the wrong place", swapped),
            ("unexpected section '## More'", lambda v: v.change(
                "summary.md", "## Promises", "## More\n\nText.\n\n## Promises"))])
        version = Version()
        (version.write(self.repo) / "summary.md").unlink()
        self.assertFinding(self.check(), "specs.summary", version, "the file is missing")

    def test_tables_of_the_summary(self):
        """V2.2: STV-003, STV-004, STV-032."""
        self.assertCases("specs.summary", Version, [
            ("section '## Promises' has no table with the columns Promise, Kept by",
             lambda v: v.change("summary.md", table(COLUMNS[2], v.promises),
                                "- You see the state (`SHO-001`).\n")),
            ("section '## What changes' has no table with the columns Topic, Before, After",
             lambda v: v.change("summary.md", "| Topic | Before | After |",
                                "| Topic | Old | New |")),
            ("section '## To approve' has no row", lambda v: setattr(v, "approve", [])),
            ("section '## To approve' has an empty cell",
             lambda v: setattr(v, "approve", [("Cost", "")])),
            ("section '## Promises' has an empty cell",
             lambda v: v.promises.append(("", "`SHO-001`")))])

    def test_citations_of_the_promises(self):
        """V2.2: STV-004. The message names the line of the row."""
        self.assertCases("specs.promise", Version, [
            ("no row with a promise", lambda v: setattr(v, "promises", []))], line=r"\d+")
        for cell, detail in (("nothing", "no citation"), ("", "no citation"),
                             ("`SHO-001`, `SHO-099`",
                              r"SHO-099 is not defined in requirements\.md")):
            with self.subTest(cell=cell):
                version = Version()
                version.promises.append(("You get it faster.", cell))
                self.put(version)
                lines = version.summary().splitlines()
                line = next(i for i, text in enumerate(lines, 1) if "faster" in text)
                self.assertFinding(self.check(), "specs.promise", version, detail, line=line)

    def test_what_counts_as_a_definition(self):
        """V2.2, V2.7: STV-004, STV-042, format requirement. Paragraphs and table rows
        define a requirement, fenced code does not."""
        version = Version()
        version.promises.append(("All forms count.", "`SHO-010`, `SHO-011`"))
        version.verification.append(("`SHO-010` to `SHO-011`", "analysis", "review step"))
        version.change("requirements.md", "## Quality\n", (
            "**SHO-010** A paragraph SHALL count.\n\n| ID | Text |\n|---|---|\n"
            "| **SHO-011** | A row SHALL count. |\n\n```text\n- **XYZ-012** An example.\n"
            "```\n\n## Quality\n"))
        self.put(version)
        self.assertClean(self.check())
        page = self.page("shop@v1")
        self.assertIn("A paragraph SHALL count.", page["shop.SHO-010"].inside("tr").text())
        self.assertIn("A row SHALL count.", page["shop.SHO-011"].inside("tr").text())
        self.assertNotIn("shop.XYZ-012", page.ids)
        version.promises[-1] = ("All forms count.", "`XYZ-012`")
        self.put(version)
        self.assertFinding(self.check(), "specs.promise", version,
                           r"XYZ-012 is not defined in requirements\.md", line=r"\d+")

    def test_required_views(self):
        """V2.3, V2.4: STV-006."""
        without = lambda v, kind: setattr(
            v, "views", [w for w in v.views if w["kind"] != kind])
        entry = lambda kind: {"kind": kind, "none": "Nobody sees it."}

        def only_alternative(v):
            without(v, "screen")
            v.images = v.images[:1]
            v.screen("other", alternative=True)

        self.assertCases("specs.views", self.feature, [
            ("no view of kind screen", lambda v: without(v, "screen")),
            ("no view of kind screen", only_alternative),
            ("no view of kind network", lambda v: without(v, "network")),
            ("screen has views and a none entry", lambda v: v.views.append(entry("screen"))),
            ("data has two none entries", lambda v: v.views.append(entry("data")))])
        version = self.feature()
        without(version, "screen")
        version.images = version.images[:1]
        version.views.append(entry("screen"))
        self.put(version)
        self.assertClean(self.check())

    def test_images_of_the_summary(self):
        """V2.4: STV-010."""
        def four(v):
            v.diagram("flow", "second", show=True)
            v.diagram("flow", "third", show=True)

        def rejected(v):
            v.screen("tabs", show=True, alternative=True)

        def unlisted(v):
            v.files["design/more.svg"] = svg("more")
            v.images.append(("More.", "design/more.svg"))

        self.assertCases("specs.summary", self.feature, [
            ("no image of a view", lambda v: setattr(v, "images", [])),
            ("4 images, limit 3", four),
            ("no image of a screen", lambda v: setattr(v, "images", v.images[:1])),
            (r"design/tabs\.svg is an alternative", rejected),
            (r"design/more\.svg is not the image of a listed view", unlisted)])

    def test_summary_without_images_when_no_view_has_one(self):
        """V2.4: STV-008, STV-010. Only a text capture and a diagram without an image."""
        version = self.feature()
        version.views, version.images = [v for v in version.views if "none" in v], []
        version.diagram("flow", "plain", image=False)
        version.screen("terminal", suffix="txt", content="$ pay <now>\n  done\n")
        self.put(version)
        result = self.check()
        self.assertClean(result, warnings=True)
        self.assertNotIn("specs/pay/v1/summary.md", result.stderr)
        views = self.page("pay@v1")["views"]
        self.assertIn("$ pay <now>\n  done", "\n".join(p.raw() for p in views.all("pre")))
        self.assertEqual(views.text().count(NO_IMAGE), 1)

    def test_files_of_views(self):
        """V2.5: STV-008, STV-032, STV-037."""
        def edit(title, **fields):
            def change(v):
                v.view(title).update(fields)
                for key in [k for k, value in fields.items() if value is None]:
                    del v.view(title)[key]
            return change

        def stale(v):
            v.files["diagrams/main.mmd"] = "flowchart TD\n"

        def big(v):
            v.screen("big", content=svg("big").ljust(1000001))

        def other_type(v):
            v.screen("moving", suffix="gif", content=b"GIF89a")

        screen, flow = "Screen orders", "Diagram main"
        self.assertCases("specs.view-file", self.feature, [
            (rf"view '{screen}': design/gone\.svg does not exist",
             edit(screen, file="design/gone.svg")),
            (rf"view '{screen}': \.\./\.\./shop/v1/diagrams/main\.svg is outside the version",
             edit(screen, file="../../shop/v1/diagrams/main.svg")),
            (rf"view '{screen}': /etc/orders\.svg is outside the version",
             edit(screen, file="/etc/orders.svg")),
            (r"view 'Screen moving': design/moving\.gif is none of .*\.svg.*\.txt.*", other_type),
            (rf"view '{flow}': diagrams/main\.svg is none of .*\.mmd.*\.dsl.*",
             edit(flow, file="diagrams/main.svg")),
            ("view 'Screen big': design/big\\.svg has 1000001 bytes, limit 1000000", big),
            (rf"view '{flow}': source_sha256 is not the digest of diagrams/main\.mmd, "
             f"expected {sha('flowchart TD' + chr(10))}", stale)])
        version = self.feature()
        version.screen("full", content=svg("full").ljust(1000000))
        self.put(version)
        self.assertClean(self.check())

    def test_view_that_is_a_link(self):
        """V2.5: STV-037. A symbolic link is refused even when it stays in the version."""
        version = self.feature()
        version.screen("linked")
        place = version.write(self.repo)
        (place / "design/linked.svg").unlink()
        os.symlink("orders.svg", place / "design/linked.svg")
        self.assertFinding(self.check(), "specs.view-file", version,
                           r"view 'Screen linked': design/linked\.svg is a link")

    def test_fields_of_views(self):
        """V2.5: STV-006, STV-007, STV-032, format view."""
        edit = lambda title, **fields: lambda v: v.view(title).update(fields)
        screen, flow = "Screen orders", "Diagram main"
        self.assertCases("specs.view-file", self.feature, [
            (r"view '.+': unknown kind 'map'",
             lambda v: v.views.append({"kind": "map", "none": "No map."})),
            (f"view '{screen}': unknown field 'note'", edit(screen, note="x")),
            (f"view '{screen}': field 'alt' is missing",
             lambda v: v.view(screen).pop("alt")),
            (r"view '\d+': field 'title' is missing",
             lambda v: v.view(screen).pop("title")),
            (f"view '{flow}': field 'source_sha256' is missing",
             lambda v: v.view(flow).pop("source_sha256")),
            (f"view '{screen}': field 'alternative' has the wrong type",
             edit(screen, alternative="no")),
            (f"view '{screen}': field 'image' is not allowed here",
             edit(screen, image="design/orders.svg"))])

    def test_required_sections(self):
        """V2.6: STV-039, STV-041."""
        self.assertCases("specs.sections", Version, [
            ("section 'Risks' is missing",
             lambda v: v.change("overview.md", "## 11. Risks", "## Dangers")),
            ("section 'Goal' is missing", lambda v: v.change("overview.md", "## Goal", "## goal")),
            ("section 'Success criteria' is empty", lambda v: v.change(
                "overview.md", "Nine of ten buyers pay, seen in the log.\n", "")),
            ("section 'Goal' is there twice", lambda v: v.change(
                "overview.md", "## Open points", "## Goal\n\nAgain.\n\n## Open points")),
            ("section 'Risks' row 2: unknown level 'huge'",
             lambda v: v.risks.append(("Flood", "huge", "Boats"))),
            ("section 'Risks' has no table with the columns Risk, Level, Response",
             lambda v: v.change("overview.md", "| Risk | Level |", "| Risk | Size |")),
            ("section 'Open points' has no table with the columns Point, Who decides, By when",
             lambda v: v.change("overview.md", "None, because all", "Not everything")),
            ("section 'Open points' row 1: empty cell",
             lambda v: setattr(v, "points", [("Colour", "the owner", "")]))],
            file="overview.md")
        self.assertCases("specs.sections", Version, [
            ("section 'Quality' is missing", lambda v: v.change(
                "requirements.md", "## Quality", "## Speed"))], file="requirements.md")

    def test_none_and_tables_are_both_valid(self):
        """V2.6: STV-041. `None, because ...` or a table, with other text beside it."""
        self.assertIn("None, because", Version().build()["overview.md"])
        version = Version()
        version.risks, version.points = [], [("Colour", "the owner", "2027-01-31")]
        version.change("overview.md", "| Point |", "Text before the table.\n\n| Point |")
        self.put(version)
        self.assertClean(self.check())

    def test_verification(self):
        """V2.7: STV-042. A range covers the requirements between its ends."""
        def rows_are(*lines):
            return lambda v: setattr(v, "verification", list(lines))

        self.assertCases("specs.verification", Version, [
            ("SHO-003 has no proof", rows_are(("`SHO-001`, `SHO-002`", "test", "J1"))),
            ("row 2: unknown method 'trust'", rows_are(
                ("`SHO-001`", "test", "J1"), ("`SHO-001` to `SHO-003`", "test, trust", "J1"))),
            ("row 1: bad range '.*SHO-003.*SHO-001.*'",
             rows_are(("`SHO-003` to `SHO-001`", "test", "J1"))),
            ("row 1: empty cell", rows_are(("`SHO-001` to `SHO-003`", "test", ""))),
            (r"SHO-099 is not defined in requirements\.md",
             lambda v: v.verification.append(("`SHO-099`", "test", "J1"))),
            ("no table with the columns Requirements, Method, Proof", lambda v: v.change(
                "journeys.md", "| Requirements |", "| Rules |"))])
        version = Version()
        rows_are(("`SHO-001` to `SHO-003`", "demonstration", "J1"))(version)
        self.put(version)
        self.assertClean(self.check())

    def test_limits_of_words_are_warnings(self):
        """V2.8: STV-033, limits. 300 and 800 words are allowed, one more is a warning."""
        def fill(short, prose):
            v = Version()
            cells = [c for row in v.changes + v.approve for c in row] + [
                promise for promise, _ in v.promises]
            fixed = sum(bool(re.search(r"\w", w)) for c in cells for w in c.split())
            v.short = " - ".join(["word"] * (short - fixed))
            v.prose = " ".join(["word"] * prose)
            return v

        self.put(fill(300, 800))
        self.assertClean(self.check())
        for version, found in ((fill(301, 800), "301 words in the first four sections, limit 300"),
                               (fill(300, 801), "801 words in the prose, limit 800")):
            self.put(version)
            result = self.check()
            self.assertClean(result, warnings=True)
            self.assertEqual(result.stderr.splitlines(), [
                f"warning: {version.where}/summary.md: {found}; fix: shorten it"])

    def test_diagram_without_an_image_is_a_warning(self):
        """V2.8, V3.7: STV-008, STV-022, STV-033. The page is made and shows the source."""
        version = Version()
        version.diagram("flow", "plain", image=False)
        version.views = [v for v in version.views if "none" not in v]
        self.put(version)
        result = self.check()
        self.assertClean(result, warnings=True)
        self.assertEqual(result.stderr.splitlines(), [
            f"warning: {version.where}/SPEC.toml: view 'Diagram plain' has no image; "
            "fix: draw it as SVG and add image and source_sha256"])
        views = self.page("shop@v1")["views"]
        self.assertOrder(views.text(), NO_IMAGE, "plain --> shop")

    def test_old_frozen_version_has_no_finding(self):
        """V2.9: STV-031. With and without --base."""
        self.put(Version(old=True), freeze=True)
        commit_all(self.repo)
        git(self.repo, "tag", "spec/shop/v1")
        self.assertClean(self.check())
        self.assertClean(self.check("--base", "HEAD"))

    def test_version_frozen_on_the_branch_is_checked_with_base(self):
        """V2.9: STV-031. Frozen here but not at the base: findings as for a draft."""
        version, = self.put(Version(old=True), freeze=True)
        result = self.check("--base", "HEAD")
        self.assertFinding(result, "specs.summary", version, "the file is missing")
        self.assertFinding(result, "specs.sections", version, "section 'Goal' is missing",
                           file="overview.md")
        self.assertFinding(result, "specs.views", version, "no view of kind context")
        self.assertNotIn("summary.md", self.check().stdout)
        self.put(Version(), freeze=True)
        self.assertClean(self.check("--base", "HEAD"))


# ---------- V3 The page shows what really changed ----------

class ChangesTest(Case):
    def two_versions(self):
        """pay@v1 frozen and pay@v2 as a draft: 001 changed, 002 only wrapped, 003 kept,
        004 removed, 005 and 006 added. CHANGES.md does not mention 001."""
        texts = {1: "The buyer SHALL pay within thirty days.",
                 2: "The buyer SHALL see the state of each order in the list."}
        old, new = (Version("pay", "feature", "PAY", n=n, basis=["shop@v1"]) for n in (1, 2))
        old.requirements = [("PAY-001", texts[1]), ("PAY-002", texts[2]),
                            ("PAY-004", "The clerk SHALL send a letter.")]
        old.verification = [("`PAY-001` to `PAY-004`", "test", "J1")]
        new.requirements = [
            ("PAY-001", texts[1].replace("thirty", "fourteen")),
            ("PAY-002", texts[2].replace(" each ", "\n  each ")),
            ("PAY-005", "The buyer SHALL get a receipt."),
            ("PAY-006", "The buyer SHALL cancel an order.")]
        new.verification = [("`PAY-001` to `PAY-006`", "test", "J1")]
        new.risks = [("Rain", "low", "Umbrella"), ("Theft", "high", "Lock"),
                     ("Noise", "medium", "Ear plugs")]
        new.files["CHANGES.md"] = (
            "# Changes\n\nWhy: a receipt helps.\n\n- Retired: `PAY-004`.\n"
            "- Added: `PAY-003` to `PAY-006`.\n\nFiles: `requirements.md`, `journeys.md`, "
            "`overview.md`.\n")
        self.put(Version(), old, freeze=True)
        return self.put(new)[0]

    def changes(self, page):
        """{ID: (group, row)} of the part changes, without its folded text."""
        found, group = {}, None
        for node in page["changes"].walk():
            if node.inside("details"):
                continue
            word = re.match(r"(Changed|Added|Removed)\b", node.text())
            if word and len(node.text()) < 30:
                group = word.group(1)
            if node.tag == "tr" and node.cells():
                rid = re.search(r"PAY-\d{3}", node.cells()[0])
                if rid:
                    found[rid.group()] = (group, node)
        return found

    def test_added_changed_and_removed(self):
        """V3.1, V3.2, V3.6: STV-023, STV-049. Old and new text; the unlisted ID is marked;
        a requirement that is only wrapped differently is not there."""
        self.two_versions()
        page = self.page("pay@v2")
        found = self.changes(page)
        self.assertEqual({rid: group for rid, (group, _) in found.items()},
                         {"PAY-001": "Changed", "PAY-005": "Added", "PAY-006": "Added",
                          "PAY-004": "Removed"})
        cells = found["PAY-001"][1].cells()
        self.assertEqual(len(cells), 3)
        self.assertIn(UNLISTED, cells[0])
        for cell, words in ((cells[1], ("pay within", "thirty")),
                            (cells[2], ("pay within", "fourteen"))):
            for word in words:
                self.assertIn(word, cell)
        self.assertNotIn("fourteen", cells[1])
        self.assertIn("The clerk SHALL send a letter.", found["PAY-004"][1].text())
        self.assertIn("The buyer SHALL get a receipt.", found["PAY-005"][1].text())
        part = page["changes"]
        self.assertEqual(part.text(skip=("details",)).count(UNLISTED), 1)
        self.assertTrue(tables(part, ("ID", "Before", "Now")))
        self.assertTrue(tables(part, ("ID", "Requirement")))

    def test_changed_words_are_marked(self):
        """V3.1: STV-045. The changed word has an element of its own in both texts."""
        self.two_versions()
        row = self.changes(self.page("pay@v2"))["PAY-001"][1]
        for word in ("thirty", "fourteen"):
            holder = row.deepest(word)
            self.assertNotIn(holder.tag, ("td", "th", "p", "div"), word)
            self.assertNotIn("The buyer", holder.text())

    def test_changed_files_and_changes_md(self):
        """V3.1: STV-023, STV-051. The files that differ, and CHANGES.md folded below."""
        self.two_versions()
        part = self.page("pay@v2")["changes"]
        shown = part.text(skip=("details",))
        for name in ("requirements.md", "journeys.md", "overview.md"):
            self.assertIn(name, shown)
        self.assertNotIn("diagrams/main.mmd", shown)
        folds = [d for d in part.all("details") if "Why: a receipt helps." in d.text()]
        self.assertEqual(len(folds), 1)
        self.assertIn("CHANGES.md", folds[0].all("summary")[0].text())

    def test_first_version(self):
        """V3.3: STV-023. A v1 says that everything is new."""
        self.put(Version())
        page = self.page("shop@v1")
        self.assertIn("First version: everything is new.", page["changes"].text())
        self.assertFigures(page, "3 new, 0 changed, 0 removed", "0 high, 1 medium, 0 low", 0,
                           "3 of 3")

    def assertFigures(self, page, requirements, risks, points, proofs):
        """The figures of the header, as in output.glance or as in the mockup."""
        text = page["header"].text()
        new, rest = requirements.split(", ", 1)
        high, others = risks.split(", ", 1)
        number = lambda figure: figure.split()[0]
        for pattern in (
                rf"requirements: {requirements}|{number(new)} requirements new {rest}",
                rf"risks: {risks}|{high} risks? {others}",
                rf"open points: {points}\b|\b{points} open points",
                rf"requirements with a proof: {proofs}|{proofs} with a proof"):
            self.assertRegex(text, re.compile(pattern, re.I))

    def test_figures_and_order_of_risks(self):
        """V3.5: STV-044. The figures match the contract; the high risk stands first."""
        self.two_versions()
        page = self.page("pay@v2")
        self.assertFigures(page, "2 new, 1 changed, 1 removed", "1 high, 1 medium, 1 low", 0,
                           "5 of 5")
        found = rows(page["risks"], ("Level", "Risk", "Response", "Version"))
        for row, words in zip(found, (("high", "Theft", "Lock"), ("medium", "Noise", "Ear plugs"),
                                      ("low", "Rain", "Umbrella")), strict=True):
            for cell, word in zip(row, (*words, "pay@v2")):
                self.assertIn(word.lower(), cell.lower())

    def test_risks_and_open_points_of_all_versions(self):
        """V3.5: STV-044. One table each; equal levels in the order of the versions."""
        concept = Version()
        concept.risks = [("Fire", "low", "Water"), ("Flood", "high", "Boats")]
        concept.points = [("Colour", "the owner", "2027-01-31")]
        feature = Version("pay", "feature", "PAY", basis=["shop@v1"])
        feature.risks = [("Theft", "high", "Lock"), ("Loss", "high", "Copies")]
        feature.points = [("Name", "the buyer", "2027-02-28")]
        self.put(concept, feature)
        page = self.page("shop@v1", "pay@v1")
        part = page["risks"]
        found = rows(part, ("Level", "Risk", "Response", "Version"))
        self.assertEqual(len(tables(part, ("Level", "Risk", "Response", "Version"))), 1)
        self.assertEqual([next(w for w in ("Fire", "Flood", "Theft", "Loss") if w in row[1])
                          for row in found], ["Flood", "Theft", "Loss", "Fire"])
        self.assertIn("pay@v1", found[1][3])
        points = rows(part, ("Point", "Who decides", "By when", "Version"))
        self.assertEqual(len(points), 2)
        self.assertIn("2027-01-31", points[0][2])
        self.assertIn("pay@v1", points[1][3])
        self.assertFigures(page, "6 new, 0 changed, 0 removed", "3 high, 0 medium, 1 low", 2,
                           "6 of 6")

    def test_version_frozen_before_the_feature(self):
        """V3.4: STV-038, STV-044, STV-049. Name as title, the notices, no prose, `not stated`."""
        self.put(Version(old=True), freeze=True)
        self.put(Version("pay", "feature", "PAY", basis=["shop@v1"]))
        page = self.page("shop@v1", "pay@v1")
        self.assertEqual(page["header"].all("h1")[0].text(), "shop@v1")
        self.assertIn("not stated for shop@v1", page["header"].text())
        self.assertNotIn("not stated for pay@v1", page["header"].text())
        old = "shop@v1 was frozen before "
        self.assertIn(old + "summaries were required.", page["summary"].text())
        self.assertIn("This version lists no diagrams or screens.", page["views"].text())
        self.assertIn(old + "this table was required.", page["risks"].text())
        self.assertIn(old + "this table was required.", page["tests"].text())
        self.assertNotIn("shop@v1", page["prose"].text())
        self.assertIn("A buyer uses pay", page["prose"].text())
        self.assertIn("First version: everything is new.", page["changes"].text())
        self.assertIn("Background of shop.", page["contract"].text())
        self.assertIn("not stated", page["shop.SHO-001"].inside("tr").text())
        self.assertNotIn("not stated", page["pay.PAY-001"].inside("tr").text())

    def test_frozen_version_with_errors_still_gives_a_page(self):
        """V3.4: STV-019, STV-022, STV-037, STV-038. Images that cannot be shown appear as
        their text alternative, and a file outside the version is not read."""
        self.put(Version())
        (self.repo / "docs/specs/outside.svg").write_text(svg("private"))
        version = Version("pay", "feature", "PAY", basis=["shop@v1"])
        version.view("Screen orders")["file"] = "design/gone.svg"
        version.screen("stolen")
        version.view("Screen stolen")["file"] = "../../outside.svg"
        version.files["diagrams/main.mmd"] = "flowchart TD\n  later --> pay\n"
        self.put(version, freeze=True)
        page = self.page("pay@v1")
        views = page["views"].text()
        self.assertIn("Picture of orders in pay.", views)
        self.assertIn("Picture of stolen in pay.", views)
        self.assertOrder(views, NO_IMAGE, "later --> pay")
        self.assertEqual(views.count(NO_IMAGE), 1)
        private = svg("private").encode()
        self.assertNotIn(base64.b64encode(private).decode()[:80], page.source)
        self.assertNotIn(">private<", page.source)
        self.assertNotIn("%3Eprivate%3C", page.source)

    def test_views(self):
        """V3.7: STV-022. Title, image, and text; the reason of `none`; alternatives apart."""
        version = Version("pay", "feature", "PAY", basis=["shop@v1"])
        version.screen("tabs", alternative=True)
        version.screen("late")
        self.put(Version(), version)
        part = self.page("pay@v1")["views"]
        text = part.text()
        for name in ("Diagram main", "Text of main in pay.", "Screen orders",
                     "Picture of orders in pay.", "No network because pay is small."):
            self.assertIn(name, text)
        self.assertOrder(text, "Screen late", "Screen tabs")
        self.assertRegex(text, re.compile("not chosen", re.I))
        self.assertEqual(len(part.all("img")), 4)
        self.assertNotIn(NO_IMAGE, text)


# ---------- V4 Findings and translation ----------

class FindingsAndTranslationTest(Case):
    def test_findings(self):
        """V4.1: STV-021, STV-025. The file stands in its part, after the summary."""
        self.put(Version())
        path = self.file("review.md", "# Round 1\n\n1. The **Größe** is unclear <b>here</b>.\n")
        page = self.page("shop@v1", "--findings", path)
        part = page["findings"]
        self.assertOrder(part.text(), "Round 1", "Größe is unclear <b>here</b>.")
        self.assertNotIn(NO_FINDINGS, page.root.text())
        self.assertEqual(part.all("details"), [])
        self.assertIn(NO_FINDINGS, self.page("shop@v1")["findings"].text())

    def test_unreadable_files(self):
        """V4.1, V4.4: STV-025, STV-026, message page.file."""
        self.put(Version())
        gone, broken = str(TOOL["tmp"] / "gone.md"), self.file("latin.md", b"Gr\xf6\xdfe\n")
        for path in (gone, broken):
            for args in (("--findings", path), ("--translation", f"shop@v1:de={path}")):
                with self.subTest(args=args):
                    self.assertNoPage(self.tool("shop@v1", *args), (
                        f"error: spec-page: cannot read {path}; "
                        "fix: name a readable UTF-8 file"))

    def test_translation(self):
        """V4.2: STV-021, STV-026, STV-028. Marked, with lang, and the original in the contract."""
        version, = self.put(Version())
        path = self.file("de.md", version.translation())
        page = self.page("shop@v1", "--translation", f"shop@v1:de={path}")
        for part, text in (("summary", "Hier geht es um shop: schön."),
                           ("summary", "Zusage 1 von shop."),
                           ("prose", "Wer in shop kauft, weiß Bescheid.")):
            holder = page[part].deepest(text)
            self.assertIsNotNone(holder, text)
            self.assertEqual(holder.lang(), "de", text)
        self.assertNotIn("what shop is about", page["summary"].text())
        self.assertNotIn("A buyer uses shop", page["prose"].text())
        for part in ("summary", "prose"):
            self.assertIn(TRANSLATED, page[part].text())
        self.assertEqual(page["summary"].deepest(TRANSLATED).lang(), "en")
        self.assertOrder(page["contract"].text(), "Here you read what shop is about.",
                         "A buyer uses shop", "The shop SHALL accept an order.")
        self.assertEqual(page["contract"].deepest("Here you read what shop").lang(), "en")

    def test_some_versions_translated(self):
        """V4.3: STV-021. Two of three: English headings, German rows marked."""
        versions = self.put(*chain())
        args = []
        for version in versions[1:]:
            path = self.file(f"{version.slug}.md", version.translation())
            args += ["--translation", f"{version.name}:de={path}"]
        part = self.page("shop@v1", "core@v1", "pay@v1", *args)["summary"]
        self.assertOrder(part.text(), "In short", "What changes", "To approve", "Promises")
        for columns, german in zip(COLUMNS, GERMAN_COLUMNS):
            self.assertEqual((len(tables(part, columns)), len(tables(part, german))), (1, 0))
        self.assertNotIn("Was sich ändert", part.text())
        self.assertEqual(part.deepest("Zusage 1 von pay.").lang(), "de")
        self.assertEqual(part.deepest("Your order in shop is accepted.").lang(), "en")
        for columns in COLUMNS:
            text = tables(part, columns)[0].text()
            self.assertEqual(text.count(TRANSLATED), 2)
            self.assertOrder(text, "shop@v1", "core@v1", TRANSLATED, "pay@v1", TRANSLATED)

    def test_all_versions_translated(self):
        """V4.3: STV-021, STV-026. All in one language: headings and columns are German."""
        args = []
        for version in self.put(*chain()):
            path = self.file(f"{version.slug}.md", version.translation())
            args += ["--translation", f"{version.name}:de={path}"]
        part = self.page("shop@v1", "core@v1", "pay@v1", *args)["summary"]
        self.assertOrder(part.text(), *GERMAN_HEADS[:4])
        for columns, german in zip(COLUMNS, GERMAN_COLUMNS):
            self.assertEqual((len(tables(part, columns)), len(tables(part, german))), (0, 1))
        self.assertEqual(part.deepest("Was sich ändert").lang(), "de")
        self.assertNotIn("What changes", part.text())

    def test_translation_that_does_not_fit(self):
        """V4.4: STV-026, message page.translation. No page."""
        version, = self.put(Version())
        good = version.translation
        row = ("Kosten", "Zu viel.")
        for detail, text in (
                ("4 sections instead of 5", good().split("## Als Text")[0]),
                ("no title", good().replace("# Bestellungen in shop\n", "", 1)),
                ("an empty section", good(prose="")),
                ("other images than the original", good(images=[])),
                ("2 rows instead of 1 in section 3", good(approve=[row, row])),
                ("2 columns instead of 3 in section 2", good(
                    changes=[("Bezahlen", "In der App")],
                    columns=(("Thema", "Nachher"), *GERMAN_COLUMNS[1:]))),
                ("an empty cell in section 3", good(approve=[("Kosten", "")])),
                ("other citations in promise 2", good(
                    promises=[("Eins.", "`SHO-001`"), ("Zwei.", "`SHO-002`")]))):
            with self.subTest(detail=detail):
                path = self.file("bad.md", text)
                self.assertNoPage(self.tool("shop@v1", "--translation", f"shop@v1:de={path}"), (
                    f"error: spec-page: {path}: {detail}; fix: translate summary.md section by "
                    "section and keep its images and citations"))

    def test_translation_of_a_version_without_summary(self):
        """V4.4: STV-026."""
        self.put(Version(old=True), freeze=True)
        path = self.file("de.md", Version().translation())
        self.assertNoPage(self.tool("shop@v1", "--translation", f"shop@v1:de={path}"), (
            f"error: spec-page: {path}: version has no summary; fix: translate summary.md "
            "section by section and keep its images and citations"))

    def test_language_of_the_repository(self):
        """V4.2: STV-028. Text of a version carries `writing.language`; headings are English."""
        settings = self.repo / "standards.toml"
        text = settings.read_text()
        self.assertIn('language = "en"', text)
        settings.write_text(text.replace('language = "en"', 'language = "fr"'))
        self.put(Version())
        page = self.page("shop@v1")
        self.assertEqual(page["contract"].deepest("The shop SHALL accept an order.").lang(), "fr")
        self.assertEqual(page["summary"].deepest("what shop is about").lang(), "fr")
        self.assertEqual(page["risks"].deepest("Risks and open points").lang(), "en")


# ---------- V5 The page is safe and usable ----------

class SafePageTest(Case):
    def hostile(self):
        """A valid concept whose texts try to break out of the page."""
        version = Version()
        version.title = 'Orders <img src=x onerror="alert(1)">'
        version.approve = [("Cost", '</td></table><script>alert("cell")</script>')]
        version.requirements[0] = ("SHO-001", (
            "It SHALL show <script>alert(1)</script>, [bad link](javascript:alert(2)), "
            "[plain](http://example.org/a), [good](https://example.org/b), "
            "![remote](https://example.org/c.png)."))
        version.files["interfaces.toml"] += 'attack = "</pre><script>alert(3)</script>"\n'
        version.files["diagrams/main.svg"] = svg("main", "<script>alert(4)</script>")
        version.view("Diagram main")["title"] = 'T"><script>alert(5)</script>'
        self.put(version)
        path = self.file("hostile.md", "<iframe src='https://example.org'></iframe>\n\n"
                         "[data](data:text/html,x) <style>body{}</style>\n")
        return self.page("shop@v1", "--findings", path)

    def test_text_is_shown_and_nothing_runs(self):
        """V5.1: STV-027, STV-030, STV-036."""
        page = self.hostile()
        self.assertEqual(page.root.all("script", "iframe", "object", "embed", "svg", "base",
                                       "form", "link"), [])
        for node in page.root.walk():
            self.assertEqual([a for a in node.attrs if a.startswith("on")], [], node.tag)
        text = page["contract"].text()
        for shown in ("<script>alert(1)</script>", "bad link", "javascript:alert(2)", "plain",
                      "</pre><script>alert(3)</script>"):
            self.assertIn(shown, text)
        self.assertIn('<script>alert("cell")</script>', page["summary"].text())
        self.assertIn('T"><script>alert(5)</script>', page["views"].text())
        self.assertIn("<iframe src='https://example.org'></iframe>", page["findings"].text())
        self.assertIn("<style>body{}</style>", page["findings"].text())
        self.assertIn('Orders <img src=x onerror="alert(1)">', page["header"].text())

    def test_only_https_and_internal_links(self):
        """V5.1: STV-036. Every link inside the page has its target."""
        page = self.hostile()
        links = [a.attrs["href"] for a in page.root.all("a") if "href" in a.attrs]
        self.assertIn("https://example.org/b", links)
        for link in links:
            self.assertRegex(link, r"^(https:|#)")
            if link.startswith("#"):
                self.assertIn(link[1:], page.ids)

    def test_page_loads_nothing(self):
        """V5.2: STV-029, STV-036. Images are data URIs; the style sheet names no address."""
        page = self.hostile()
        images = page.root.all("img")
        self.assertTrue(images)
        for image in images:
            self.assertRegex(image.attrs["src"], r"^data:image/(svg\+xml|png|jpeg|webp)[;,]")
            self.assertTrue(image.attrs.get("alt"))
        for node in page.root.walk():
            self.assertFalse({"srcset", "background", "poster", "data", "ping"} & set(node.attrs))
        self.assertNotRegex(page.css(), r"(?i)@import|url\((?!\s*['\"]?data:)")

    def test_content_security_policy(self):
        """V5.1: STV-030. Only the own style sheet, by its hash, and embedded images."""
        page = self.hostile()
        policies = [m.attrs["content"] for m in page.root.all("meta")
                    if m.attrs.get("http-equiv", "").lower() == "content-security-policy"]
        self.assertEqual(len(policies), 1)
        rules = {part.split()[0]: part.split()[1:]
                 for part in policies[0].split(";") if part.strip()}
        style, = page.root.all("style")
        digest = base64.b64encode(hashlib.sha256("".join(style.children).encode()).digest())
        self.assertEqual(rules.pop("default-src"), ["'none'"])
        style_sources = rules.pop("style-src", None) or rules.pop("style-src-elem")
        self.assertEqual(style_sources, [f"'sha256-{digest.decode()}'"])
        self.assertEqual(rules.pop("img-src"), ["data:"])
        for name, sources in rules.items():
            self.assertLessEqual(set(sources), {"'none'"}, name)
        self.assertEqual([n.tag for n in page.root.walk() if "style" in n.attrs], [])

    def test_ids_are_unique(self):
        """V5.1, V1.3: STV-024. Every id stands once, and each requirement has its own."""
        self.put(*chain())
        page = self.page("shop@v1", "core@v1", "pay@v1")
        self.assertEqual([i for i, nodes in page.ids.items() if len(nodes) > 1], [])
        for slug, prefix in (("shop", "SHO"), ("core", "COR"), ("pay", "PAY")):
            for n in (1, 2, 3):
                self.assertIn(f"{slug}.{prefix}-00{n}", page.ids)

    def test_requirements_catalog_and_journeys_are_tables(self):
        """V5.5: STV-049, output.catalog."""
        self.put(Version())
        page = self.page("shop@v1")
        contract, tests = page["contract"], page["tests"]
        found = {row[0]: row for row in rows(contract, ("ID", "Requirement", "Proof"))}
        self.assertEqual(sorted(found), ["SHO-001", "SHO-002", "SHO-003"])
        self.assertIn("The shop SHALL show the state of an order.", found["SHO-002"][1])
        self.assertIn("J1", found["SHO-002"][2])
        self.assertIn("Pay in shop", found["SHO-002"][2])
        steps = rows(tests, ("Step", "What happens"))
        self.assertEqual([row[0] for row in steps], ["J1.1", "J1.2"])
        self.assertIn("The buyer sees the state (SHO-002).", steps[1][1])
        proofs = tables(tests, ("Requirements", "Method", "Proof"))[0]
        self.assertEqual(len(rows(proofs, ("Requirements", "Method", "Proof"))), 2)
        topics = rows(contract, ("Topic", "Content"))
        self.assertEqual([row[0].rstrip(":") for row in topics], ["Data", "Secrets"])
        self.assertIn("shop stores nothing.", topics[0][1])
        entries = rows(contract, ("Entry", "Content"))
        self.assertEqual([row[0] for row in entries], ["shop.paid", "late", "mode", "1"])
        self.assertIn('text: "Paid <now>" exit: 0', entries[0][1])
        self.assertIn('"direct"', entries[2][1])
        self.assertIn('verb: "POST" retries: 3', entries[3][1])
        source = (self.repo / "docs/specs/shop/v1/interfaces.toml").read_text()
        self.assertIn(source.strip(), [p.raw().strip() for p in contract.all("pre")])
        catalog = tables(contract, ("Entry", "Content"))[0].inside("details")
        self.assertOrder(catalog.text(), "message", "shop.paid", "operations", "mode",
                         "operations.call", "POST", "# Catalog of shop: a comment")

    def test_catalog_in_another_format(self):
        """V5.5: output.catalog. A YAML catalog appears only as its text."""
        version = Version()
        del version.files["interfaces.toml"]
        version.files["interfaces.yaml"] = "message:\n  - id: a <b>\n    exit: 0\n"
        self.put(version)
        contract = self.page("shop@v1")["contract"]
        self.assertEqual(tables(contract, ("Entry", "Content")), [])
        self.assertIn("message:\n  - id: a <b>\n    exit: 0",
                      "\n".join(p.raw() for p in contract.all("pre")))

    def test_only_marked_parts_are_folded(self):
        """V5.5: STV-051. Journeys, catalog, overview, and summary have a named fold."""
        self.put(Version())
        page = self.page("shop@v1")
        for part in ("header", "summary", "risks", "findings", "prose", "views"):
            self.assertEqual(page[part].all("details"), [], part)
            self.assertIsNone(page[part].inside("details"), part)
        for part, text, label in (("tests", "The buyer pays", "journey"),
                                  ("contract", "# Catalog of shop: a comment", "interface|catalog"),
                                  ("contract", "Background of shop.", "overview"),
                                  ("contract", "Here you read what shop is about.", "summary")):
            fold = page[part].deepest(text).inside("details")
            self.assertIsNotNone(fold, text)
            self.assertRegex(fold.all("summary")[0].text().lower(), label)
        for text in ("The shop SHALL accept an order.", "stores nothing."):
            self.assertIsNone(page["contract"].deepest(text).inside("details"))
        self.assertIsNone(
            tables(page["tests"], ("Requirements", "Method", "Proof"))[0].inside("details"))

    def test_cells_carry_the_name_of_their_column(self):
        """V5.4 (the part a program can check): STV-050."""
        self.put(*chain())
        page = self.page("shop@v1", "pay@v1")
        checked = 0
        for columns in (*COLUMNS, ("ID", "Requirement", "Proof"), ("Step", "What happens"),
                        ("Level", "Risk", "Response", "Version"), ("Entry", "Content")):
            for found in tables(page.root, columns):
                for row in found.all("tr"):
                    cells = [c for c in row.children if isinstance(c, Node)]
                    if len(cells) != len(columns) or row.cells() == list(columns):
                        continue
                    for name, cell in list(zip(columns, cells))[1:]:
                        checked += 1
                        self.assertTrue(
                            name in cell.text() or any(name in str(v) for n in cell.walk()
                                                       for v in n.attrs.values())
                            or f'"{name}"' in page.css(), (name, cell.text()))
        self.assertGreater(checked, 20)

    def test_same_bytes_and_no_change(self):
        """V5.6: STV-018. UTF-8 and \\n whatever the environment says; nothing is written."""
        version = Version()
        version.short = "Größe, žluťoučký, 注文 and → arrows."
        self.put(version)
        path = self.file("review.md", "Fine — really.\r\nSecond line.\r\n")
        status = lambda: git(self.repo, "status", "--porcelain", "-uall").stdout
        before, outputs = status(), []
        for env in ({"PYTHONHASHSEED": "1"},
                    {"PYTHONHASHSEED": "2", "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0",
                     "LC_ALL": "C", "TZ": "Asia/Tokyo"}):
            result = self.tool("shop@v1", "--findings", path, env=env)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            outputs.append(result.stdout)
        self.assertEqual(outputs[0], outputs[1])
        self.assertNotIn(b"\r", outputs[0])
        self.assertIn(version.short, Page(outputs[0])["summary"].text())
        self.assertEqual(status(), before)

    def test_unknown_version(self):
        """V5.7: STV-019, message page.unknown. No page, also when others exist."""
        self.put(Version())
        for name in ("shop@v2", "nothing@v1"):
            self.assertNoPage(self.tool("shop@v1", name), (
                f"error: spec-page: {name} does not exist; fix: name a version in docs/specs/"))

    def test_draft_with_an_error_gives_the_finding(self):
        """V5.7, V2: STV-019. The finding of check-specs in place of the page."""
        version = Version()
        version.promises = [("Something.", "`SHO-099`")]
        self.put(version)
        lines = [x for x in self.check().stdout.splitlines() if "summary.md:" in x]
        self.assertEqual(len(lines), 1, "one finding of check-specs")
        self.assertNoPage(self.tool("shop@v1"), lines[0])
        (version.write(self.repo) / "requirements.md").unlink()
        self.assertNoPage(self.tool("shop@v1"), None)

    def test_usage_errors(self):
        """V5.7: STV-017, command spec-page: exit 2 and no page."""
        version, = self.put(Version())
        path = self.file("de.md", version.translation())
        german = ("--translation", f"shop@v1:de={path}")
        self.assertEqual(self.tool("shop@v1", *german).returncode, 0)
        for args in ((), ("shop@v1", "shop@v1"), ("shop@v1", "--nothing"),
                     ("shop@v1", "--findings", path, "--findings", path),
                     ("shop@v1", *german, "--translation", f"shop@v1:fr={path}"),
                     ("shop@v1", "--translation", f"pay@v1:de={path}"),
                     ("shop@v1", "--translation", f"shop@v1:d!={path}"),
                     ("shop@v1", "--findings")):
            with self.subTest(args=args):
                self.assertNoPage(self.tool(*args), None, code=2)

    def test_five_large_versions(self):
        """V5.8: STV-046. Five versions with 100 requirements each within 10 seconds."""
        self.put(Version())
        names = []
        for letter in "ABCDE":
            slug = f"part-{letter.lower()}"
            version = Version(slug, "feature", f"P{letter}X", basis=["shop@v1"])
            version.requirements = [
                (f"P{letter}X-{i:03}", f"Case {i} of {slug} SHALL end well.")
                for i in range(1, 101) if i != 3]
            version.verification = [(f"`P{letter}X-001` to `P{letter}X-100`", "test", "J1")]
            self.put(version)
            names.append(version.name)
        start = time.monotonic()
        page = self.page(*names)
        self.assertLess(time.monotonic() - start, 10)
        self.assertEqual(len(rows(page["contract"], ("ID", "Requirement", "Proof"))), 500)


if __name__ == "__main__":
    unittest.main()
