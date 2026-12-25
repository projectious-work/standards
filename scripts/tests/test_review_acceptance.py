# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Acceptance tests of standards-contract-review@v2, journeys V1 to V8.

The tests know only the contract. They write specification versions into a
temporary copy of the repository and run `check-specs` and `spec-page` as a subprocess.
Steps that need a browser, a printer, or a person are not covered here.
"""
import base64, hashlib, html.parser, json, os, re, shutil, subprocess, sys, tempfile
import time, unittest, urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import GIT_ENV, QUESTIONS, REASONS, commit_all, copy_repo, git, run

PARTS = {
    "changes": "What changes", "look": "What it looks like", "open": "What is still open",
    "risks": "The main risks", "decide": "What you decide"}
HEADS = ("In short", "What changes", "What it looks like", "What you decide", "Promises",
         "The contract in prose")
COLUMNS = (("Topic", "Before", "After"), ("Point", "What it means"), ("Promise", "Kept by"))
GERMAN_HEADS = ("Kurz gesagt", "Was sich ändert", "So sieht es aus", "Was du entscheidest",
                "Zusagen", "Als Text")
GERMAN_COLUMNS = (("Thema", "Vorher", "Nachher"), ("Punkt", "Bedeutung"),
                  ("Zusage", "Gehalten durch"))
TRANSLATED = "Translation. The original in the contract applies."
UNLISTED = "Not mentioned in CHANGES.md"
NO_IMAGE = "No current drawing of this diagram. Its source:"
NO_FINDINGS = "No review findings were handed in."
APPROVAL = ("Your approval covers this version as a whole, identified by its fingerprint. The "
            "binding text stands here; the parts above explain it.")

# finding: file (with the line where the message has one) and the text after "fix: "
FINDINGS = {
    "specs.summary": (r"summary\.md: ", "follow the format of summary.md"),
    "specs.promise": (r"summary\.md:{line}: ", "cite the requirement that keeps the promise"),
    "specs.sections": (r"{file}: ", "write the section, or say in one sentence why it does "
                                    "not apply"),
    "specs.verification": (r"journeys\.md: ", "name a method and a proof for each requirement"),
    "specs.answers": (r"SPEC\.toml: ", "answer each question of the rulebook"),
    "specs.steps": (r"{file}: ", "number the steps and name one in 'By when'"),
    "specs.drawing": (r"{file}: ", "correct the drawing, or split it into two"),
    "specs.views": (r"SPEC\.toml: ", "correct the view or the answer"),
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


def summary(title, short, changes, decide, promises, images, prose, more=(), heads=HEADS,
            columns=COLUMNS):
    """summary.md in the format `summary`; `more` are sections (place, name, text)."""
    shown = "".join(f"![{alt}]({path})\n\n" for alt, path in images)
    parts = [(heads[0], short), (heads[1], table(columns[0], changes)), (heads[2], shown),
             (heads[3], table(columns[1], decide)), (heads[4], table(columns[2], promises)),
             (heads[5], prose)]
    for place, name, text in reversed(more):
        parts.insert(HEADS.index(place) + 1, (name, text))
    return f"# {title}\n" + "".join(f"\n## {name}\n\n{text.strip()}\n" for name, text in parts)


def drawing(**sorts):
    """The TOML text of a drawing; node="a b" stands for boxes side by side."""
    out = []
    for sort, entries in sorts.items():
        for entry in entries:
            out += [f"[[{sort}]]"] + [f"{k} = {json.dumps(v)}" for k, v in entry.items()] + [""]
    return "\n".join(out)


def node(name, column, row=0, **more):
    return {"id": name.lower().replace(" ", "-"), "name": name, "column": column, "row": row} | more


def link(start, end, text="x", **more):
    return {"from": start, "to": end, "text": text, **more}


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
        self.decide = [("Cost", f"Each payment in {slug} costs a little.")]
        self.promises = [(f"Your order in {slug} is accepted.", f"`{prefix}-001`"),
                         ("You see its state.", f"`{prefix}-002`, `{prefix}-003`")]
        self.prose = f"A buyer uses {slug} and *knows* what happens."
        self.images, self.more = [], []
        self.answers = {q: f"{slug} is small." if q in REASONS else False for q in QUESTIONS}
        self.verification = [(f"`{prefix}-001`", "test", "J1"),
                             (f"`{prefix}-002` to `{prefix}-003`", "test, inspection", "J1")]
        if kind == "architecture":
            self.answers["architecture"] = True
            self.diagram("context", "main", show=True)
            self.diagram("container", "blocks")
        else:
            self.answers["process"] = True
            self.diagram("flow", "main", show=True)
        if kind == "feature":
            self.screen("orders", show=True)

    def diagram(self, kind, name, show=False, data=None, **more):
        """List a drawing: two boxes and a line, or the given data."""
        self.files[f"diagrams/{name}.toml"] = data or drawing(
            node=[node(f"Box {name}", 0), node(f"The {self.slug}", 1, new=True)],
            link=[link(f"box-{name}", f"the-{self.slug}", "sends", new=True)])
        view = {"kind": kind, "title": f"Diagram {name}", "file": f"diagrams/{name}.toml",
                "caption": f"Below {name}.", "alt": f"Text of {name} in {self.slug}."}
        self.views.append(view | more)
        if show:
            self.images.append((view["alt"], view["file"]))

    def screen(self, name, show=False, suffix="svg", content=None, **more):
        """List a screen design, which is its own image."""
        path = f"design/{name}.{suffix}"
        self.files[path] = svg(name) if content is None else content
        self.views.append({"kind": "screen", "title": f"Screen {name}", "file": path,
                           "caption": f"Under {name}.", "alt": f"Picture of {name} in {self.slug}."} | more)
        if show:
            self.images.append((f"Picture of {name} in {self.slug}.", path))

    def view(self, title):
        return next(v for v in self.views if v.get("title") == title)

    def summary(self, **more):
        fields = dict(title=self.title, short=self.short, changes=self.changes,
                      decide=self.decide, promises=self.promises, images=self.images,
                      prose=self.prose, more=self.more)
        return summary(**{**fields, **more})

    def translation(self, **more):
        """A complete German translation of summary.md."""
        return self.summary(**{**dict(
            title=f"Bestellungen in {self.slug}", short=f"Hier geht es um {self.slug}: schön.",
            changes=[("Bezahlen", f"Per Brief an {self.slug}", "In der App")
                     for _ in self.changes],
            decide=[("Kosten", f"Jede Zahlung in {self.slug} kostet etwas.")
                    for _ in self.decide],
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
        if hasattr(self, "answers"):
            head += ["", "[answers]"] + [f"{k} = {json.dumps(v)}" for k, v in self.answers.items()]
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
        """V1.1, V1.2: STV-017, STV-021, STV-053, STV-066. Drafts of three kinds, one page."""
        self.put(*chain())
        page = self.page("shop@v1", "core@v1", "pay@v1")
        names = ["header", *PARTS, "context", "containers", "flow", "selection", "contract"]
        self.assertEqual([n.attrs["id"] for n in page.root.walk()
                          if n.tag in ("section", "header")], names)
        header = page["header"]
        self.assertEqual([h.text() for h in header.all("h1", "h2")],
                         ["Orders in shop & more", "Orders in core & more", "Orders in pay & more"])
        self.assertOrder(header.text(), "This is a draft. Nothing is approved yet.",
                         "what shop is about", "what core is about", "what pay is about")
        linked = {a.attrs.get("href") for a in page.root.all("a")}
        for i, (part, heading) in enumerate(PARTS.items(), 1):
            self.assertEqual(page[part].all("h1", "h2", "h3")[0].text(), f"{i} {heading}")
            self.assertIn(f"#{part}", linked)
        self.assertEqual(next(iter(page.root.all("html"))).attrs.get("lang"), "en")
        for part, texts in (("changes", ("By letter to {}",)), ("look", ("Below main.",)),
                            ("decide", ("Each payment in {} costs",))):
            wanted = []
            for kind, slug in (("Concept", "shop"), ("Architecture", "core"), ("Feature", "pay")):
                wanted += [f"{kind} {slug}@v1", *(t.format(slug) for t in texts)]
            self.assertOrder(page[part].text(), *wanted)

    def test_versions_keep_the_order_of_the_arguments(self):
        """V1.1: STV-017, STV-021. Each part follows the order given."""
        self.put(*chain())
        page = self.page("pay@v1", "shop@v1")
        self.assertEqual(page["header"].all("h1")[0].text(), "Orders in pay & more")
        for part in ("flow", "selection", "decide"):
            self.assertOrder(page[part].text(), "Feature pay@v1", "Concept shop@v1")
        self.assertOrder(page["contract"].text(), "A buyer uses pay", "The pay SHALL accept",
                         "A buyer uses shop", "The shop SHALL accept")
        self.assertNotIn("Orders in core", page.root.text())

    def test_begin_and_end_of_the_contract(self):
        """V1.3: STV-024. Two marks, and in between everything in its order."""
        self.put(*chain())
        text = self.page("shop@v1", "pay@v1")["contract"].text()
        self.assertEqual(text.count("The contract begins here"), 2)
        for slug, prefix in (("shop", "SHO"), ("pay", "PAY")):
            self.assertOrder(text, APPROVAL, "The contract begins here", f"{slug}@v1",
                             "The contract in prose", f"A buyer uses {slug}", "Promises",
                             "1. Behaviour", f"{prefix}-001", "2. Quality", f"{prefix}-003",
                             "3. Security and data", "How it is tested", f"Pay in {slug}",
                             f"Catalog of {slug}", f"Background of {slug}",
                             "The contract ends here")

    def test_contents(self):
        """V8.4 (the part a program can check): STV-045, output.contents."""
        self.put(*chain())
        groups = lambda *names: [[b.text(), [a.text() for a in b.parent.all("a")]]
                                 for b in self.page(*names).root.all("nav")[0].all("b")]
        found = groups("core@v1")
        self.assertEqual([g[0] for g in found],
                         ["Essentials", "Architecture", "Background", "The contract"])
        self.assertEqual(found[1][1], ["Context", "Building blocks"])
        self.assertEqual(found[2][1], ["Why you see these parts"])
        self.assertEqual(found[3][1], ["Behaviour", "Quality", "Security and data"])
        self.assertEqual(groups("core@v1", "pay@v1")[3][1], ["core@v1", "pay@v1"])

    def test_images_are_embedded(self):
        """V1.2: STV-010, STV-029."""
        self.put(*chain())
        image, = self.page("core@v1", "pay@v1")["look"].all("img")
        self.assertEqual(image.attrs["alt"], "Picture of orders in pay.")
        kind, _, data = image.attrs["src"].partition(",")
        self.assertEqual(kind, "data:image/svg+xml;base64")
        self.assertEqual(base64.b64decode(data).decode(), svg("orders"))

    def test_before_and_after(self):
        """V1.2: STV-010, STV-022. Both pictures side by side, each with its text, below the
        title of the view."""
        version = Version("pay", "feature", "PAY", basis=["shop@v1"])
        version.files["design/old.svg"] = svg("old")
        version.view("Screen orders").update(before="design/old.svg", before_alt="As it was.")
        self.put(Version(), version)
        part = self.page("pay@v1")["look"]
        self.assertEqual([i.attrs["alt"] for i in part.all("img")],
                         ["As it was.", "Picture of orders in pay."])
        self.assertOrder(part.text(), "Before", "After", "Under orders.")

    def test_promise_leads_to_its_requirement(self):
        """V1.3: STV-024, STV-051. The definition stands in the contract, not in a fold."""
        self.put(*chain())
        page = self.page("shop@v1", "core@v1", "pay@v1")
        for rid, text in (("pay.v1.PAY-001", "The pay SHALL accept an order."),
                          ("shop.v1.SHO-002", "The shop SHALL show the state of an order.")):
            links = [a for a in page["contract"].all("a") if a.attrs.get("href") == f"#{rid}"
                     and "accepted" in a.inside("tr").text() + "accepted" * (rid[-1] == "2")]
            self.assertEqual(links[0].text(), rid.split(".")[2])
            target = page[rid]
            self.assertIn(page["contract"], list(target.up()))
            self.assertIsNone(target.inside("details"))
            self.assertIn(text, target.inside("tr").text())

    def test_every_citation_in_the_journeys_is_a_link(self):
        """V1.3: STV-024. A citation links to the definition that the page holds."""
        self.put(*chain())
        page = self.page("core@v1", "pay@v1")
        seen = 0
        for node in page["contract"].walk():
            if node.inside("details") or node.tag == "span":
                continue
            for text in (c for c in node.children if isinstance(c, str)):
                for rid in re.findall(r"\b(?:PAY|COR)-\d{3}\b", text):
                    seen += 1
                    link = node.inside("a")
                    self.assertIsNotNone(link, f"{rid} in {text!r}")
                    slug = {"PAY": "pay", "COR": "core"}[rid[:3]]
                    self.assertEqual(link.attrs.get("href"), f"#{slug}.v1.{rid}")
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
            holder = page["contract"].deepest(sha(text))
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
            "shop@v1")["contract"].text()))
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
        """V1.1, V1.4, V3.9: STV-017, STV-020, STV-031. The versions that define this feature."""
        names = ("standards-architecture@v10", "standards-contract-review@v2")
        places = ["docs/specs/" + name.replace("@", "/") for name in names]
        for name in ("standards@v8", *names):
            git(self.repo, "checkout", "-q", TOOL["original"], "--",
                f"docs/specs/{name.split('@')[0]}")
        git(self.repo, "rm", "-rqf", "--", *places)
        commit_all(self.repo)
        git(self.repo, "checkout", "-q", TOOL["original"], "--", *places)
        result = self.check("--base", "HEAD")
        self.assertEqual([line for line in result.stdout.splitlines()
                          if line.startswith("error:") and any(p in line for p in places)], [])
        self.assertIn("The tool draws the diagrams", self.page(*names)["decide"].text())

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
        self.assertIn("what shop is about", page["header"].text())


# ---------- V2 The content decides the parts ----------

class PartsTest(Case):
    def sections(self, page):
        return [n.attrs["id"] for n in page.root.all("section")]

    def small(self, kind="concept"):
        """A version that answers every question with no."""
        version = Version(kind=kind)
        version.answers["process"] = "One step."
        version.views, version.images = [{"kind": "screen", "none": "Nobody sees it."}], []
        version.by_look = "```text\n$ pay\npaid\n```"
        version.change("summary.md", "## What it looks like\n\n\n",
                       f"## What it looks like\n\n{version.by_look}\n")
        return version

    def test_only_the_five_parts(self):
        """V2.1, V2.7: STV-053, STV-067, STV-010."""
        self.put(self.small())
        self.assertClean(self.check())
        page = self.page("shop@v1")
        self.assertEqual(self.sections(page), [*PARTS, "selection", "contract"])
        self.assertIn("$ pay\npaid", page["look"].all("pre")[0].raw())
        found = rows(page["selection"], ("Question to the contract", "Answer",
                                         "Parts of the page"))
        self.assertEqual(len(found), 15)
        self.assertIn(["Are there three or more steps, or a branch?", "No One step.", "Flow"],
                      found)

    def test_a_part_brings_others(self):
        """V2.2: STV-053, STV-006."""
        version = Version("core", "architecture", "COR")
        version.answers["module"] = True
        version.diagram("component", "inside")
        self.put(version)
        page = self.page("core@v1")
        self.assertEqual(self.sections(page)[5:8], ["context", "containers", "components"])
        version.views = [v for v in version.views if v["kind"] != "context"]
        version.images = [("Blocks.", "diagrams/blocks.toml")]
        self.put(version)
        self.assertFinding(self.check(), "specs.views", version, "no view of kind context, "
                           "because question 'architecture' is answered with yes")

    def test_a_needed_part_can_say_none(self):
        """V2.3, V2.8: STV-057."""
        version = Version()
        version.answers.update(data=True, network=True)
        version.diagram("data", "tables")
        version.diagram("network", "wires", data=drawing(
            node=[node("A", 0), node("B", 1)], link=[link(
                "a", "b", "asks", protocol="HTTPS", port="443", sign_in="token", data="orders")]))
        version.views.append({"kind": "context", "none": "It stands in core@v1."})
        version.more = [("What you decide", "Data", table(
            ("Data", "Kept for", "About people"), [("Orders", "A year", "Names")])),
            ("What you decide", "What you or others have to do", table(
                ("Who", "What to do"), [("Everybody", "Nothing")]))]
        self.put(version)
        self.assertClean(self.check())
        page = self.page("shop@v1")
        self.assertIn("Everybody", page["migration"].text())
        self.assertIn("It stands in core@v1.", page["context"].text())
        self.assertIn("Also on the page:", page["selection"].text())

    def planned(self):
        version = Version()
        version.answers.update(options=True, plan=True)
        option = "{}\n\n- For: Good {}\n- Against: Bad {}\n- Effort: {}\n"
        version.more = [
            ("What it looks like", "Options with pros and cons", "".join(
                f"### {name}\n\n" + option.format(f"Way {n}.", n, n, n) + "\n"
                for n, name in enumerate(("First", "Second (recommended)", "Third"), 1))),
            ("What it looks like", "Plan", table(("Step", "Result", "When"), [
                ("Step 1: Build", "It runs", "now"), ("Step 2: Sell", "Money", "later")]))]
        version.points = [("Colour", "the owner", "Step 2")]
        return version

    def test_options_and_plan(self):
        """V2.4: STV-058, STV-059."""
        self.put(self.planned())
        self.assertClean(self.check())
        page = self.page("shop@v1")
        self.assertEqual(page["options"].text().count("Recommended"), 1)
        self.assertOrder(page["options"].text(), "First", "Way 1.", "Good 1", "Bad 1", "Effort",
                         "Recommended Second", "Third")
        self.assertOrder(page["milestones"].text(), "now", "Step 1: Build", "It runs", "Step 2")
        self.assertRegex(page.css(), r"\.options\{display:grid;[^}]*repeat\(auto-fit")
        cards = [e for e in page["options"].all("div") if e.attrs.get("class", "").startswith("option")]
        self.assertEqual([e.attrs["class"] for e in cards],
                         ["options", "option", "option chosen", "option"])

    def test_translated_options(self):
        """V7.2, V2.4: STV-026, STV-058. The same cards with the texts of the translation."""
        version, = self.put(self.planned())
        text = version.build()["summary.md"]
        for old, new in (("(recommended)", "(empfohlen)"), ("- For:", "- Dafür:"),
                         ("- Against:", "- Dagegen:"), ("- Effort:", "- Aufwand:"),
                         ("Way 2.", "Weg 2.")):
            text = text.replace(old, new)
        path = self.file("de.md", text)
        part = self.page("shop@v1", "--translation", f"shop@v1:de={path}")["options"]
        cards = [e for e in part.all("div") if e.attrs.get("class", "") in ("option", "option chosen")]
        self.assertEqual(["Recommended" in e.text() for e in cards], [False, True, False])
        self.assertOrder(cards[1].text(), "Second", "Weg 2.", "Dafür", "Good 2", "Dagegen", "Bad 2",
                         "Aufwand")
        for old, new, kept in (("Second (empfohlen)", "Second (deletes all)", "(deletes all)"),
                               ("- Dafür: Good 2\n", "- Dafür: Good 2\n- Nachteil: slow\n", "Nachteil")):
            path = self.file("de.md", text.replace(old, new))
            part = self.page("shop@v1", "--translation", f"shop@v1:de={path}")["options"]
            self.assertIn(kept, part.text())
        version = self.planned()   # two points for the second option, one of them with another name
        version.change("summary.md", "- For: Good 2\n", "- For: Good 2\n- For: Fast\n")
        self.put(version)
        two = text.replace("- Dafür: Good 2\n", "- Dafür: Good 2\n- {}: Fast\n")
        for name, count in (("Dafür", 3), ("Nachteil", 0)):
            path = self.file("de.md", two.format(name))
            part = self.page("shop@v1", "--translation", f"shop@v1:de={path}")["options"]
            self.assertIn(name, part.text())
            self.assertIn("Fast", part.text())
            self.assertEqual(sum(e.attrs.get("class", "") in ("option", "option chosen")
                                 for e in part.all("div")), count)

    def test_broken_options_and_steps(self):
        """V3.5: STV-058, STV-059."""
        for old, new, detail in (
                ("### First", "### First (recommended)", "2 recommended options"),
                ("- Against: Bad 1\n", "", "option 'First': no point against"),
                ("- For: Good 1\n", "- For: Good 1\n- Cheap\n", "option 'First': no list"),
                ("- Effort: 3\n", "- Time: 3\n",
                 "option 'Third': other criteria than the first option")):
            with self.subTest(detail):
                version = self.planned()
                version.change("summary.md", old, new)
                self.put(version)
                result = self.check()
                self.assertIn(detail, result.stdout)
                self.assertFinding(result, "specs.summary", version, ".*")
        version = self.planned()
        version.points = [("Colour", "the owner", "2027-01-31")]
        self.put(version)
        self.assertFinding(self.check(), "specs.steps", version,
                           "open point 1 names no step of the plan", file="overview.md")
        version = self.planned()
        version.points = [("Colour", "the owner", "Step 3")]
        self.put(version)
        self.assertFinding(self.check(), "specs.steps", version,
                           "open point 1 names no step of the plan", file="overview.md")
        version = self.planned()
        version.change("summary.md", "Step 2: Sell", "Sell")
        self.put(version)
        self.assertFinding(self.check(), "specs.steps", version,
                           "row 2 of the plan does not start with 'Step 2:'", file="summary.md")

    def test_answers(self):
        """V2.5: STV-054, STV-055."""
        def answer(**values):
            return lambda v: v.answers.update(values)

        for detail, change, kind in (
                ("question 'costs' has no answer", lambda v: v.answers.pop("costs"), "concept"),
                ("'network' needs a reason for its no", answer(network=False), "concept"),
                ("unknown question 'colour'", answer(colour=True), "concept"),
                ("'costs' is not true, false, or a reason", answer(costs=1), "concept"),
                ("an architecture answers 'architecture' with true",
                 answer(architecture="None."), "architecture")):
            with self.subTest(detail):
                version = Version(kind=kind)
                change(version)
                self.put(version)
                self.assertFinding(self.check(), "specs.answers", version, detail)

    def test_section_and_answer_agree(self):
        """V2.6, V2.8: STV-056, STV-006."""
        costs = ("What you decide", "Costs", table(("What", "Once", "Per month", "Basis"),
                                                   [("Server", "0", "20", "price list")]))
        version = Version()
        version.more = [costs]
        self.put(version)
        self.assertFinding(self.check(), "specs.summary", version, "section 'Costs' is there, "
                           "but question 'costs' is answered with no")
        version.answers["costs"] = True
        self.put(version)
        self.assertClean(self.check())
        self.assertIn("price list", self.page("shop@v1")["costs"].text())
        version.more = []
        self.put(version)
        self.assertFinding(self.check(), "specs.summary", version, "section 'Costs' is missing, "
                           "because question 'costs' is answered with yes")
        version = Version()
        version.diagram("sequence", "talk", data=drawing(
            participant=[{"id": "a", "name": "A"}, {"id": "b", "name": "B"}],
            message=[link("a", "b")]))
        self.put(version)
        self.assertFinding(self.check(), "specs.views", version, "a view of kind sequence is "
                           "there, but question 'messages' is answered with no")

    def test_bundle_without_a_rulebook(self):
        """V2.9: STV-071."""
        self.put(Version(old=True))
        for name in ("review-parts.toml", "theme.toml"):
            with self.subTest(name):
                file = self.repo / "standards" / name
                text = file.read_text()
                file.unlink()
                self.assertNoPage(self.tool("shop@v1"), (
                    f"error: spec-page: standards/{name} is missing in this bundle; "
                    "fix: add the file"))
                if name == "review-parts.toml":
                    self.assertNotIn("docs/specs/shop", self.check().stdout)
                file.write_text(text)


# ---------- V3 A draft is incomplete ----------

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
        """V3.1: STV-001, STV-032."""
        def swapped(v):
            text = v.summary()
            a, b, c = (text.index(f"## {head}") for head in HEADS[3:])
            v.by_hand = {"summary.md": text[:a] + text[b:c] + text[a:b] + text[c:]}

        self.assertCases("specs.summary", Version, [
            ("no title", lambda v: v.change("summary.md", f"# {v.title}\n", "")),
            ("section 'What you decide' is missing, because the part is always there", lambda v: v.change(
                "summary.md", "## What you decide\n\n" + table(COLUMNS[1], v.decide), "")),
            ("section 'In short' is empty", lambda v: v.change(
                "summary.md", v.short + "\n", "")),
            ("section '(What you decide|Promises)' is in the wrong place", swapped),
            ("unexpected section 'More'", lambda v: v.change(
                "summary.md", "## Promises", "## More\n\nText.\n\n## Promises"))])
        version = Version()
        (version.write(self.repo) / "summary.md").unlink()
        self.assertFinding(self.check(), "specs.summary", version, "the file is missing")

    def test_tables_of_the_summary(self):
        """V3.2: STV-003, STV-004, STV-032."""
        self.assertCases("specs.summary", Version, [
            ("section 'Promises' has no table with the columns Promise, Kept by",
             lambda v: v.change("summary.md", table(COLUMNS[2], v.promises),
                                "- You see the state (`SHO-001`).\n")),
            ("section 'What changes' has no table with the columns Topic, Before, After",
             lambda v: v.change("summary.md", "| Topic | Before | After |",
                                "| Topic | Old | New |")),
            ("section 'What you decide' has no row", lambda v: setattr(v, "decide", [])),
            ("section 'What you decide' has an empty cell",
             lambda v: setattr(v, "decide", [("Cost", "")])),
            ("section 'Promises' has an empty cell",
             lambda v: v.promises.append(("", "`SHO-001`")))])

    def test_citations_of_the_promises(self):
        """V3.2: STV-004. The message names the line of the row."""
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
        """V3.2, V3.7: STV-004, STV-042, format requirement. Paragraphs and table rows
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
        self.assertIn("A paragraph SHALL count.", page["shop.v1.SHO-010"].inside("tr").text())
        self.assertIn("A row SHALL count.", page["shop.v1.SHO-011"].inside("tr").text())
        self.assertNotIn("shop.v1.XYZ-012", page.ids)
        version.promises[-1] = ("All forms count.", "`XYZ-012`")
        self.put(version)
        self.assertFinding(self.check(), "specs.promise", version,
                           r"XYZ-012 is not defined in requirements\.md", line=r"\d+")

    def test_images_of_the_part_look(self):
        """V3.3: STV-010."""
        def four(v):
            v.diagram("flow", "second", show=True)
            v.diagram("flow", "third", show=True)

        def rejected(v):
            v.screen("tabs", show=True, alternative=True)

        def unlisted(v):
            v.files["design/more.svg"] = svg("more")
            v.images.append(("More.", "design/more.svg"))

        self.assertCases("specs.summary", self.feature, [
            ("4 images, one to three are needed, .*", four),
            ("no image of a screen", lambda v: setattr(v, "images", v.images[:1])),
            (r"design/tabs\.svg is an alternative", rejected),
            (r"design/more\.svg is not the file of a listed view", unlisted)])
        self.assertCases("specs.summary", Version, [
            ("0 images, one to three are needed, .*", lambda v: v.change(
                "summary.md", "![Text of main in shop.](diagrams/main.toml)", "Text."))])

    def test_views_and_none_entries(self):
        """V3.4: STV-006, STV-009, STV-057."""
        entry = lambda kind: {"kind": kind, "none": "Nobody sees it."}
        without = lambda v, kind: setattr(v, "views", [w for w in v.views if w["kind"] != kind])

        def no_screen(v):
            without(v, "screen")
            v.images = v.images[:1]

        def none_instead(v):
            without(v, "flow")
            v.images = v.images[1:]
            v.views.append(entry("flow"))

        self.assertCases("specs.views", self.feature, [
            ("no view of kind screen, because a feature needs it or a reason", no_screen),
            ("kind screen has a none entry and a view",
             lambda v: v.views.append(entry("screen"))),
            ("kind flow has a none entry and a yes to 'process'", none_instead),
            ("kind state allows no none entry", lambda v: v.views.append(entry("state")))])

    def test_files_of_views(self):
        """V3.4: STV-032, STV-037."""
        edit = lambda title, **fields: lambda v: v.view(title).update(fields)
        screen, flow = "Screen orders", "Diagram main"
        self.assertCases("specs.view-file", self.feature, [
            (rf"view '{screen}': design/gone\.svg does not exist",
             edit(screen, file="design/gone.svg")),
            (rf"view '{screen}': \.\./\.\./shop/v1/diagrams/main\.toml is outside the version",
             edit(screen, file="../../shop/v1/diagrams/main.toml")),
            (rf"view '{screen}': /etc/orders\.svg is outside the version",
             edit(screen, file="/etc/orders.svg")),
            (r"view 'Screen moving': design/moving\.gif is none of .*\.svg.*\.txt.*",
             lambda v: v.screen("moving", suffix="gif", content=b"GIF89a")),
            (rf"view '{flow}': design/orders\.svg is none of .*\.toml.*",
             edit(flow, file="design/orders.svg")),
            ("view 'Screen big': design/big\\.svg has 1000001 bytes, limit 1000000",
             lambda v: v.screen("big", content=svg("big").ljust(1000001)))])
        version = self.feature()
        version.screen("full", content=svg("full").ljust(1000000))
        self.put(version)
        self.assertClean(self.check())

    def test_view_that_is_a_link(self):
        """V3.4: STV-037. A symbolic link is refused even when it stays in the version."""
        version = self.feature()
        version.screen("linked")
        place = version.write(self.repo)
        (place / "design/linked.svg").unlink()
        os.symlink("orders.svg", place / "design/linked.svg")
        self.assertFinding(self.check(), "specs.view-file", version,
                           r"view 'Screen linked': design/linked\.svg is a link")

    def test_fields_of_views(self):
        """V3.4: STV-006, STV-007, STV-032, format view."""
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
            (f"view '{flow}': field 'caption' is missing",
             lambda v: v.view(flow).pop("caption")),
            (f"view '{screen}': field 'alternative' has the wrong type",
             edit(screen, alternative="no")),
            (f"view '{screen}': unknown field 'image'",
             edit(screen, image="design/orders.svg"))])

    def test_required_sections(self):
        """V3.6: STV-039, STV-041."""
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
        """V3.6: STV-041. `None, because ...` or a table, with other text beside it."""
        self.assertIn("None, because", Version().build()["overview.md"])
        version = Version()
        version.risks, version.points = [], [("Colour", "the owner", "2027-01-31")]
        version.change("overview.md", "| Point |", "Text before the table.\n\n| Point |")
        self.put(version)
        self.assertClean(self.check())

    def test_verification(self):
        """V3.7: STV-042. A range covers the requirements between its ends."""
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
        """V3.8: STV-033, limits. 200 and 800 words are allowed, one more is a warning."""
        def fill(short, prose):
            v = Version()
            v.short, v.prose = " - ".join(["word"] * short), " ".join(["word"] * prose)
            return v

        self.put(fill(200, 800))
        self.assertClean(self.check())
        for version, found in ((fill(201, 800), "201 words in section 'In short', limit 200"),
                               (fill(200, 801), "801 words in the prose, limit 800")):
            self.put(version)
            result = self.check()
            self.assertClean(result, warnings=True)
            self.assertEqual(result.stderr.splitlines(), [
                f"warning: {version.where}/summary.md: {found}; fix: shorten it"])

    def test_old_frozen_version_has_no_finding(self):
        """V3.9: STV-031. With and without --base."""
        self.put(Version(old=True), freeze=True)
        commit_all(self.repo)
        git(self.repo, "tag", "spec/shop/v1")
        self.assertClean(self.check())
        self.assertClean(self.check("--base", "HEAD"))

    def test_version_frozen_on_the_branch_is_checked_with_base(self):
        """V3.9: STV-031. Frozen here but not at the base: findings as for a draft."""
        version, = self.put(Version(old=True), freeze=True)
        result = self.check("--base", "HEAD")
        self.assertFinding(result, "specs.summary", version, "the file is missing")
        self.assertFinding(result, "specs.sections", version, "section 'Goal' is missing",
                           file="overview.md")
        self.assertFinding(result, "specs.answers", version, r"no \[answers\]")
        self.assertNotIn("summary.md", self.check().stdout)
        self.put(Version(), freeze=True)
        self.assertClean(self.check("--base", "HEAD"))


# ---------- V4 Drawings ----------

def box_of(picture, name):
    """(x, y, width, height, lines of text) of the box with this name."""
    for group in picture.all("g"):
        shape = group.all("rect", "path")[0]
        if "node" in group.attrs.get("class", "") and name in group.text():
            return (*(float(shape.attrs[k]) for k in ("x", "y", "width", "height")),
                    [t for t in group.all("tspan") if t.text() != "new"])
    raise AssertionError(name)


class DrawingTest(Case):
    def drawn(self, data, kind="flow", question="process"):
        version = Version()
        if kind != "flow":
            version.views, version.answers["process"] = [], "One step."
            version.images = [("Text of extra in shop.", "diagrams/extra.toml")]
        version.answers[question] = True
        version.diagram(kind, "extra", data=data)
        return version

    def test_person_product_and_new_box(self):
        """V4.1: STV-060 to STV-062."""
        self.put(self.drawn(drawing(
            node=[node("Buyer", 0, role="person"), node("Shop <1>", 1, role="main", type="ours"),
                  node("Bank", 2, new=True, text="takes the money")],
            link=[{**link("buyer", "shop-1", "orders")}, link("shop-1", "bank", "asks", new=True)])
            .replace("shop-<1>", "shop-1")))
        self.assertClean(self.check())
        page = self.page("shop@v1")
        svg_ = page["flow"].all("svg")[1]
        self.assertOrder(svg_.text(), "Buyer", "Shop <1>", "ours", "Bank")
        self.assertIn("(new)", svg_.text())
        self.assertIn("new", [t.text() for t in svg_.all("text")])
        table_ = tables(page["flow"], ("From", "To", "What happens"))[1]
        self.assertIsNotNone(table_.inside("details"))
        self.assertEqual(rows(table_, ("From", "To", "What happens"))[1],
                         ["Shop <1>", "Bank", "asks new"])
        edges = [e for e in svg_.all("path") if "edge" in e.attrs.get("class", "")]
        self.assertEqual([e.attrs["class"] for e in edges], ["edge old", "edge new"])
        for edge, left, right in zip(edges, ("Buyer", "Shop <1>"), ("Shop <1>", "Bank")):
            start, end = map(float, re.fullmatch(r"M(\S+) \S+H(\S+)", edge.attrs["d"]).groups())
            a, b = box_of(svg_, left), box_of(svg_, right)
            self.assertEqual((start, end), (a[0] + a[2], b[0]))   # from edge to edge
            self.assertIn("marker-end", edge.attrs)
        self.assertRegex(page.css(), r"\.node\.new>:first-child\{[^}]*stroke-width:3")
        self.assertRegex(page.css(), r"\.edge\.new\{[^}]*stroke-width:3")

    def test_largest_drawing(self):
        """V4.2: STV-061. Every text is short enough for its line, and no line touches a box
        that it does not connect."""
        cells = ((0, 0), (1, 0), (3, 0), (4, 0), (0, 1), (3, 1), (2, 2), (3, 2), (4, 2), (1, 3),
                 (3, 3), (1, 4))
        ways = "5-2 6-7 7-8 3-2 10-7 1-0 5-7 11-9 4-0 10-8 5-8 5-6 8-3 4-1 10-9 6-9 2-1 11-6 9-4 1-9"
        text = "one two three four five six seven eight"
        self.put(self.drawn(drawing(
            node=[node(f"Largest name {i:02} two lines at all", c, r, id=f"b{i}",
                       type="twenty-two characters.", text=("many words in here " * 4)[:70].strip())
                  for i, (c, r) in enumerate(cells)],
            link=[link(*(f"b{i}" for i in way.split("-")), text) for way in ways.split()])))
        self.assertClean(self.check())
        picture = self.page("shop@v1")["flow"].all("svg")[1]
        boxes = [box_of(picture, f"Largest name {i:02}") for i in range(12)]
        for x, y, w, h, inside in boxes:
            self.assertEqual(len(inside), 7)
            for line in inside:
                self.assertTrue(x < float(line.attrs["x"]) < x + w)
                self.assertTrue(y + 10 < float(line.attrs["y"]) < y + h)
        edges = [e.attrs["d"] for e in picture.all("path") if "edge" in e.attrs.get("class", "")]
        self.assertEqual(len(edges), 20)
        for d in edges:
            x1, y1 = map(float, re.match(r"M(\S+) ([\d.]+)", d).groups())
            for sort, end in re.findall(r"([HV])([\d.]+)", d):
                x2, y2 = (float(end), y1) if sort == "H" else (x1, float(end))
                for x, y, w, h, _ in boxes:
                    self.assertFalse(min(x1, x2) < x + w and max(x1, x2) > x
                                     and min(y1, y2) < y + h and max(y1, y2) > y, d)
                x1, y1 = x2, y2

    def test_refused_drawings(self):
        """V4.3: STV-060, STV-061."""
        two = [node("A", 0), node("B", 1)]
        for detail, data in (
                ("'a' and 'b' share a cell", dict(node=[node("A", 0), node("B", 0)])),
                ("link 1: unknown node 'c'", dict(node=two, link=[link("a", "c")])),
                ("the line from 'a' to 'c' runs through 'b'",
                 dict(node=[*two, node("C", 2)], link=[link("a", "c")])),
                (r"word 'W{30}' is longer than its line", dict(node=[node("W" * 30, 0)])),
                ("13 nodes, limit 12", dict(node=[
                    node(f"N{i}", i % 4, i // 4) for i in range(13)])),
                ("node 1: field 'column' has the wrong form", dict(node=[node("A", 5)])),
                ("node 1: unknown field 'color'", dict(node=[node("A", 0, color="red")])),
                ("the texts of a-b and a-c stand in the same place", dict(
                    node=[*two, node("C", 1, 1)], link=[link("a", "b"), link("a", "c")])),
                ("the lines a-c and b-c2 run over the same piece", dict(
                    node=[node("A", 0), node("B", 0, 1), node("C", 1, 2), node("C2", 1, 3)],
                    link=[link("a", "c"), link("b", "c2")])),
                ("zones 'X' and 'Y' share a cell", dict(node=two, zone=[
                    {"name": n, "columns": [0, 1], "rows": [0, 0]} for n in "XY"])),
                ("'a' lies only partly in zone 'X'", dict(node=[node("A", 0, height=2)], zone=[
                    {"name": "X", "columns": [0, 0], "rows": [0, 0]}]))):
            with self.subTest(detail):
                version = self.drawn(drawing(**data))
                self.put(version)
                self.assertFinding(self.check(), "specs.drawing", version, detail,
                                   file="diagrams/extra.toml")

    def test_network(self):
        """V4.4: STV-062."""
        full = dict(protocol="HTTPS", port="443", sign_in="token", data="orders")
        make = lambda **more: self.drawn(drawing(
            node=[node("Browser", 0), node("Shop", 1)], link=[link("browser", "shop", "asks", **more)],
            zone=[{"name": "Private", "columns": [1, 1], "rows": [0, 0],
                   "trust_boundary": True}]), "network", "network")
        version = make(**{k: v for k, v in full.items() if k != "port"})
        version.views.append({"kind": "context", "none": "Small."})
        self.put(version)
        self.assertFinding(self.check(), "specs.drawing", version,
                           "link 1: field 'port' is missing", file="diagrams/extra.toml")
        version = make(**full)
        version.views.append({"kind": "context", "none": "Small."})
        self.put(version)
        columns = ("From", "To", "What happens", "Direction", "Protocol", "Port", "Sign-in",
                   "Data", "Crosses a trust boundary")
        found, = tables(self.page("shop@v1")["network"], columns)
        self.assertIsNone(found.inside("details"))
        self.assertEqual(rows(found, columns), [["Browser", "Shop", "asks", "one way", "HTTPS",
                                                 "443", "token", "orders", "yes"]])
        picture = self.page("shop@v1")["network"].all("svg")[0]
        frame, = [e for e in picture.all("rect") if "zone" in e.attrs.get("class", "")]
        self.assertEqual(frame.attrs["class"], "zone border")
        self.assertIn("(trust boundary)", picture.text())
        x, y, w, h, _ = box_of(picture, "Shop")
        fx, fy, fw, fh = (float(frame.attrs[k]) for k in ("x", "y", "width", "height"))
        self.assertTrue(fx < x and fy < y and x + w < fx + fw and y + h < fy + fh)
        self.assertGreater(fx, box_of(picture, "Browser")[0] + 178)
        self.assertRegex(self.page("shop@v1").css(), r"\.zone\.border\{[^}]*stroke-dasharray")
        version = make(**full, both=True)
        version.views.append({"kind": "context", "none": "Small."})
        self.put(version)
        found, = tables(self.page("shop@v1")["network"], columns)
        self.assertEqual(rows(found, columns)[0][3], "both ways")

    def test_sequence(self):
        """V4.5: STV-060, STV-061."""
        version = self.drawn(drawing(
            participant=[{"id": "a", "name": "Buyer"}, {"id": "b", "name": "Shop"}],
            message=[link("a", "b", "orders"), link("b", "a", "thanks", reply=True)]),
            "sequence", "messages")
        version.views.append({"kind": "flow", "none": "Small."})
        self.put(version)
        self.assertClean(self.check())
        picture = self.page("shop@v1")["sequence"].all("svg")[0]
        self.assertOrder(picture.text(), "orders", "thanks")
        lanes = [e for e in picture.all("path") if e.attrs.get("class") == "lane"]
        middles = [x + w / 2 for x, _, w, _, _ in (box_of(picture, n) for n in ("Buyer", "Shop"))]
        self.assertEqual([float(re.match(r"M(\S+)", e.attrs["d"]).group(1)) for e in lanes], middles)
        ways = [tuple(map(float, re.fullmatch(r"M(\S+) (\S+)H(\S+)", e.attrs["d"]).groups()))
                for e in picture.all("path") if "edge" in e.attrs.get("class", "")]
        self.assertEqual([(a, b) for a, _, b in ways], [tuple(middles), tuple(middles[::-1])])
        self.assertLess(ways[0][1], ways[1][1])
        long = " ".join(c * 15 for c in "wxyz")[:60]
        version.files["diagrams/extra.toml"] = drawing(
            participant=[{"id": "a", "name": "Buyer"}, {"id": "b", "name": "Shop"}],
            message=[link("a", "b", long)])
        self.put(version)
        self.assertFinding(self.check(), "specs.drawing", version,
                           "'a-b' needs 4 lines, there is room for 3", file="diagrams/extra.toml")


# ---------- V5 Another look, the same content ----------

class ThemeTest(Case):
    def theme(self, old="", new="", more=""):
        """A company theme in docs/theme.toml, with one change."""
        text = (self.repo / "standards/theme.toml").read_text()
        text = text.replace('name = "Neutral"', 'name = "Sample"').replace("#2f5d62", "#8a1f7a")
        text += '\n[logo]\nfile = ["logo.svg", "logo.svg"]\nalt = "Sample company"\n' + more
        self.assertIn(old, text)
        (self.repo / "docs/theme.toml").write_text(text.replace(old, new, 1) if old else text)
        (self.repo / "docs/logo.svg").write_text(svg("logo"))
        settings = self.repo / "standards.toml"
        if "[theme]" not in settings.read_text():
            settings.write_text(settings.read_text() + '\n[theme]\nfile = "docs/theme.toml"\n')

    def test_same_content_in_two_looks(self):
        """V5.1, V5.2: STV-063, STV-064, STV-070."""
        self.put(Version())
        neutral = self.tool("shop@v1").stdout.decode()
        self.assertIn("Theme: Neutral, standards/theme.toml, SHA-256", neutral)
        self.theme()
        company = self.tool("shop@v1").stdout.decode()
        self.assertIn("Theme: Sample, docs/theme.toml, SHA-256", company)
        self.assertIn("#8a1f7a", company)
        self.assertIn(self.digest("docs/theme.toml", "docs/logo.svg", "docs/logo.svg"), company)
        self.assertEqual(Page(company.encode())["header"].all("img")[0].attrs["alt"],
                         "Sample company")

        def bare(html):
            html = re.sub(r'<style id="theme">.*?</style>', "", html, flags=re.S)
            html = re.sub(r"style-src '[^']*'", "", html)
            html = re.sub(r'<img class="logo.*?>', "", html)
            return re.sub(r"<footer>.*?</footer>", "", html, flags=re.S)

        self.assertEqual(bare(neutral), bare(company))
        (self.repo / "docs/own.woff2").write_bytes(b"typeface")
        self.theme('body = ["Segoe UI"', 'body = ["Own"', more='\n[[typeface]]\nfamily = "Own"\n'
                   'weight = "400"\nfile = "own.woff2"\n')
        own = self.tool("shop@v1").stdout.decode()
        self.assertEqual(bare(neutral), bare(own))
        self.assertIn('@font-face{font-family:"Own"', own)
        self.assertIn('--font-body:"Own"', own)

    def digest(self, *files):
        return hashlib.sha256(b"".join((self.repo / f).read_bytes() for f in files)).hexdigest()

    def test_refused_themes(self):
        """V5.3: STV-065, STV-069, STV-037."""
        self.put(Version())
        for detail, old, new in (
                ("role 'ink' is missing", "\nink = ", "\n# ink = "),
                ("soft on ground has the contrast", '"#62655c"', '"#cccccc"'),
                (r"soft on ground has the contrast .* \(dark\)", '"#a9aca3"', '"#444444"'),
                ("unknown field 'color.shade'", "\nink = ", '\nshade = ["#000000", "#ffffff"]\nink = '),
                ("is outside the directory of the theme", "\n[logo]", '\n[[typeface]]\nfamily = "A"\n'
                 'weight = "400"\nfile = "../own.woff2"\n\n[logo]'),
                ("has the wrong form", '"#33352f"', '"red;} body{display:none"'),
                ("is outside the directory of the theme", '["logo.svg"', '["../logo.svg"')):
            with self.subTest(detail):
                self.theme(old, new)
                result = self.tool("shop@v1")
                self.assertNoPage(result, None)
                self.assertRegex(result.stdout.decode(), rf"(?m)^error: docs/theme\.toml: .*{detail}"
                                 r".*; fix: correct the theme \(UID-\d{3}\)$")
        self.theme()
        (self.repo / "docs/logo.svg").unlink()
        os.symlink("theme.toml", self.repo / "docs/logo.svg")
        def refused(cause):
            result = self.tool("shop@v1")
            self.assertNoPage(result, None)
            self.assertIn(f"error: docs/theme.toml: {cause}; fix: correct the theme (UID-",
                          result.stdout.decode())
        refused("logo.svg is a link")
        (self.repo / "docs/logo.svg").unlink()
        (self.repo / "docs/logo.svg").write_text(" " * 1000001)
        refused("logo.svg has 1000001 bytes, limit 1000000")
        (self.repo / "docs/theme.toml").unlink()
        refused("the file does not exist")


# ---------- V6 The page shows what really changed ----------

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
        """{ID: (group, row)} of the part wording, without its folded text."""
        found, group = {}, None
        for node in page["wording"].walk():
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
        """V6.1, V6.2, V6.6: STV-023, STV-049. Old and new text; the unlisted ID is marked;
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
        part = page["wording"]
        self.assertEqual(part.text(skip=("details",)).count(UNLISTED), 1)
        self.assertTrue(tables(part, ("ID", "Before", "Now")))
        self.assertTrue(tables(part, ("ID", "Requirement")))

    def test_changed_words_are_marked(self):
        """V6.1: STV-023. The changed word has an element of its own in both texts."""
        self.two_versions()
        row = self.changes(self.page("pay@v2"))["PAY-001"][1]
        for word in ("thirty", "fourteen"):
            holder = row.deepest(word)
            self.assertNotIn(holder.tag, ("td", "th", "p", "div"), word)
            self.assertNotIn("The buyer", holder.text())

    def test_changed_files_and_changes_md(self):
        """V6.1: STV-023, STV-051. The files that differ, and CHANGES.md folded below."""
        self.two_versions()
        part = self.page("pay@v2")["wording"]
        shown = part.text(skip=("details",))
        for name in ("requirements.md", "journeys.md", "overview.md"):
            self.assertIn(name, shown)
        self.assertNotIn("diagrams/main.mmd", shown)
        folds = [d for d in part.all("details") if "Why: a receipt helps." in d.text()]
        self.assertEqual(len(folds), 1)
        self.assertIn("CHANGES.md", folds[0].all("summary")[0].text())

    def test_first_version(self):
        """V6.3: STV-023. A v1 has no part `wording`."""
        self.put(Version())
        self.assertNotIn("wording", self.page("shop@v1").ids)

    def test_seven_risks(self):
        """V6.5: STV-044. The high ones first, five open, all in the fold."""
        version = self.two_versions()
        version.risks = [(f"Risk {i}", level, "Act") for i, level in enumerate(
            ("low", "high", "medium", "low", "medium", "high", "low"))]
        self.put(version)
        part = self.page("pay@v2")["risks"]
        self.assertIn("Risks: 2 high, 2 medium, 3 low.", part.text())
        few, all_ = tables(part, ("Risk", "Level", "Response"))
        names = lambda t: [row[0][-1] for row in rows(t, ("Risk", "Level", "Response"))]
        self.assertEqual((names(few), names(all_)), (list("15240"), list("1524036")))
        self.assertIsNone(few.inside("details"))
        self.assertIsNotNone(all_.inside("details"))

    def test_risks_and_open_points_of_all_versions(self):
        """V6.5: STV-044. One table each; equal levels in the order of the versions."""
        concept = Version()
        concept.risks = [("Fire", "low", "Water"), ("Flood", "high", "Boats")]
        concept.points = [("Colour", "the owner", "2027-01-31")]
        feature = Version("pay", "feature", "PAY", basis=["shop@v1"])
        feature.risks = [("Theft", "high", "Lock"), ("Loss", "high", "Copies")]
        feature.points = [("Name", "the buyer", "2027-02-28")]
        self.put(concept, feature)
        page = self.page("shop@v1", "pay@v1")
        found = rows(page["risks"], ("Risk", "Level", "Response", "Contract"))
        self.assertEqual([row[0] for row in found], ["Flood", "Theft", "Loss", "Fire"])
        self.assertIn("pay@v1", found[1][3])
        self.assertEqual(len(tables(page["open"], ("Point", "Who decides", "By when"))), 1)
        self.assertOrder(page["open"].text(), "shop@v1", "Colour", "pay@v1", "Name")
        self.assertIn("2 open points.", page["open"].text())

    def test_version_frozen_before_the_feature(self):
        """V6.4: STV-038. Name as title, the notice, and the full contract."""
        self.put(Version(old=True), freeze=True)
        self.put(Version("pay", "feature", "PAY", basis=["shop@v1"]))
        page = self.page("shop@v1", "pay@v1")
        self.assertEqual(page["header"].all("h1")[0].text(), "shop@v1")
        notice = "shop@v1 was frozen before this part was required."
        for part in ("header", *PARTS, "selection", "contract"):
            self.assertIn(notice, page[part].text(), part)
        self.assertNotIn("pay@v1 was frozen", page.root.text())
        self.assertIn("Background of shop.", page["contract"].text())
        self.assertIn("not stated", page["shop.v1.SHO-001"].inside("tr").text())
        self.assertNotIn("not stated", page["pay.v1.PAY-001"].inside("tr").text())

    def test_version_frozen_with_version_1_of_the_format(self):
        """V6.4: STV-038. Its Mermaid diagram as the image it holds, `To approve` as decisions."""
        version = Version(old=True)
        version.files["summary.md"] = (
            "# Old\n\n## In short\n\nShort.\n\n## What changes\n\n"
            + table(COLUMNS[0], [("A", "B", "C")]) + "\n![M](diagrams/m.svg)\n\n## To approve\n\n"
            + table(COLUMNS[1], [("Cost", "Ten")]) + "\n## Promises\n\n"
            + table(COLUMNS[2], [("P", "`SHO-001`")]) + "\n## The contract in prose\n\nProse.\n")
        version.files |= {"diagrams/m.mmd": "flowchart TD\n", "diagrams/m.svg": svg("m")}
        view = {"kind": "flow", "title": "M", "file": "diagrams/m.mmd", "alt": "The m."}
        version.views = [view | {"image": "diagrams/m.svg", "source_sha256": sha("flowchart TD\n")}]
        self.put(version, freeze=True)
        page = self.page("shop@v1")
        self.assertIn("Ten", page["decide"].text())
        self.assertEqual(len(page["changes"].all("img")), 0)
        for part in ("look", "flow"):
            self.assertEqual([i.attrs["alt"] for i in page[part].all("img")], ["The m."])
        version.files["diagrams/m.mmd"] = "flowchart LR\n"
        self.put(version, freeze=True)
        self.assertOrder(self.page("shop@v1")["flow"].text(), NO_IMAGE, "flowchart LR")

    def test_version_frozen_with_an_older_rulebook(self):
        """V6.4: STV-038."""
        version = Version()
        version.answers["moon"] = version.answers.pop("costs")
        self.put(version, freeze=True)
        found = rows(self.page("shop@v1")["selection"],
                     ("Question to the contract", "Answer", "Parts of the page"))
        self.assertIn(["Does it cost money?", "not asked", "Costs"], found)
        self.assertIn(["moon", "No", ""], found)

    def test_frozen_version_with_errors_still_gives_a_page(self):
        """V6.4: STV-019, STV-022, STV-037, STV-038. Images that cannot be shown appear as
        their text alternative, and a file outside the version is not read."""
        self.put(Version())
        (self.repo / "docs/specs/outside.svg").write_text(svg("private"))
        version = Version("pay", "feature", "PAY", basis=["shop@v1"])
        version.view("Screen orders")["file"] = "design/gone.svg"
        version.screen("stolen")
        version.view("Screen stolen")["file"] = "../../outside.svg"
        self.put(version, freeze=True)
        page = self.page("pay@v1")
        self.assertIn("Picture of orders in pay.", page.root.text())
        self.assertIn("Picture of stolen in pay.", page["contract"].text())
        private = svg("private").encode()
        self.assertNotIn(base64.b64encode(private).decode()[:80], page.source)
        self.assertNotIn(">private<", page.source)

    def test_views(self):
        """V6.7: STV-022. A view that no part shows stands in the contract; alternatives apart."""
        version = Version("pay", "feature", "PAY", basis=["shop@v1"])
        version.screen("tabs", alternative=True)
        version.screen("late")
        self.put(Version(), version)
        page = self.page("pay@v1")
        self.assertOrder(page["flow"].text(), "Diagram main", "Below main.")
        text = page["contract"].text()
        self.assertOrder(text, "Screen late", "not chosen", "Screen tabs", "Picture of tabs in pay.")
        self.assertNotIn("Screen orders", text.split("Description (SPEC.toml)")[0])


# ---------- V4 Findings and translation ----------

class FindingsAndTranslationTest(Case):
    def test_findings(self):
        """V7.1: STV-021, STV-025. The file stands in its part, after the summary."""
        self.put(Version())
        path = self.file("review.md", "# Round 1\n\n1. The **Größe** is unclear <b>here</b>.\n")
        page = self.page("shop@v1", "--findings", path)
        part = page["review"]
        self.assertOrder(part.text(), "Round 1", "Größe is unclear <b>here</b>.")
        self.assertNotIn(NO_FINDINGS, page.root.text())
        self.assertNotIn("review", self.page("shop@v1").ids)
        self.assertEqual(part.all("details"), [])
        self.assertIn(NO_FINDINGS, self.page("shop@v1")["header"].text())

    def test_unreadable_files(self):
        """V7.1, V7.3: STV-025, STV-026, message page.file."""
        self.put(Version())
        gone, broken = str(TOOL["tmp"] / "gone.md"), self.file("latin.md", b"Gr\xf6\xdfe\n")
        for path in (gone, broken):
            for args in (("--findings", path), ("--translation", f"shop@v1:de={path}")):
                with self.subTest(args=args):
                    self.assertNoPage(self.tool("shop@v1", *args), (
                        f"error: spec-page: cannot read {path}; "
                        "fix: name a readable UTF-8 file"))

    def test_translation(self):
        """V7.2: STV-026, STV-028. Marked, with lang, and the original in the contract."""
        version, = self.put(Version())
        path = self.file("de.md", version.translation())
        page = self.page("shop@v1", "--translation", f"shop@v1:de={path}")
        self.assertEqual(page["header"].all("h1")[0].text(), "Bestellungen in shop")
        for part, text in (("header", "Hier geht es um shop: schön."),
                           ("changes", "Per Brief an shop"), ("decide", "Jede Zahlung in shop"),
                           ("contract", "Zusage 1 von shop."),
                           ("contract", "Wer in shop kauft, weiß Bescheid.")):
            holder = page[part].deepest(text)
            self.assertIsNotNone(holder, text)
            self.assertEqual(holder.lang(), "de", text)
            self.assertIn(TRANSLATED, page[part].text())
        self.assertNotIn("what shop is about", page["header"].text())
        self.assertEqual(page["header"].deepest(TRANSLATED).lang(), "en")
        self.assertOrder(page["contract"].text(), "Wer in shop kauft", "The contract begins here",
                         "A buyer uses shop", "Your order in shop is accepted.",
                         "The shop SHALL accept an order.", "Here you read what shop is about.",
                         "The contract ends here")

    def test_some_versions_translated(self):
        """V7.2: STV-026. One of two; the headings of the page stay English."""
        versions = self.put(*chain())
        path = self.file("pay.md", versions[2].translation())
        page = self.page("shop@v1", "pay@v1", "--translation", f"pay@v1:de={path}")
        part = page["decide"]
        self.assertOrder(part.text(), "What you decide", "shop@v1", "Each payment in shop",
                         "pay@v1", TRANSLATED, "Jede Zahlung in pay")
        self.assertEqual(part.deepest("Each payment in shop").lang(), "en")
        self.assertEqual(part.deepest("Jede Zahlung in pay").lang(), "de")

    def test_translation_that_does_not_fit(self):
        """V7.3: STV-026, message page.translation. No page."""
        version, = self.put(Version())
        good = version.translation
        row = ("Kosten", "Zu viel.")
        for detail, text in (
                ("5 sections instead of 6", good().split("## Als Text")[0]),
                ("no title", good().replace("# Bestellungen in shop\n", "", 1)),
                ("an empty section", good(prose="")),
                ("other images than the original", good(images=[("Other.", "diagrams/other.toml")])),
                ("2 rows instead of 1 in section 4", good(decide=[row, row])),
                ("2 columns instead of 3 in section 2", good(
                    changes=[("Bezahlen", "In der App")],
                    columns=(("Thema", "Nachher"), *GERMAN_COLUMNS[1:]))),
                ("an empty cell in section 4", good(decide=[("Kosten", "")])),
                ("other citations in promise 2", good(
                    promises=[("Eins.", "`SHO-001`"), ("Zwei.", "`SHO-002`")]))):
            with self.subTest(detail=detail):
                path = self.file("bad.md", text)
                self.assertNoPage(self.tool("shop@v1", "--translation", f"shop@v1:de={path}"), (
                    f"error: spec-page: {path}: {detail}; fix: translate summary.md section by "
                    "section and keep its images and citations"))

    def test_translation_of_a_version_without_summary(self):
        """V7.3: STV-026."""
        self.put(Version(old=True), freeze=True)
        path = self.file("de.md", Version().translation())
        self.assertNoPage(self.tool("shop@v1", "--translation", f"shop@v1:de={path}"), (
            f"error: spec-page: {path}: version has no summary; fix: translate summary.md "
            "section by section and keep its images and citations"))

    def test_language_of_the_repository(self):
        """V7.2: STV-028. Text of a version carries `writing.language`; headings are English."""
        settings = self.repo / "standards.toml"
        text = settings.read_text()
        self.assertIn('language = "en"', text)
        settings.write_text(text.replace('language = "en"', 'language = "fr"'))
        self.put(Version())
        page = self.page("shop@v1")
        self.assertEqual(page["contract"].deepest("The shop SHALL accept an order.").lang(), "fr")
        self.assertEqual(page["header"].deepest("what shop is about").lang(), "fr")
        self.assertEqual(page["risks"].deepest("The main risks").lang(), "en")


# ---------- V8 The page is safe and usable ----------

class SafePageTest(Case):
    def hostile(self):
        """A valid concept whose texts try to break out of the page."""
        version = Version()
        version.title = 'Orders <img src=x onerror="alert(1)">'
        version.decide = [("Cost", '</td></table><script>alert("cell")</script>')]
        version.requirements[0] = ("SHO-001", (
            "It SHALL show <script>alert(1)</script>, [bad link](javascript:alert(2)), "
            "[plain](http://example.org/a), [good](https://example.org/b), "
            "![remote](https://example.org/c.png)."))
        version.files["interfaces.toml"] += 'attack = "</pre><script>alert(3)</script>"\n'
        version.screen("evil", show=True, content=svg("evil", "<script>alert(4)</script>"))
        version.files["diagrams/main.toml"] = drawing(node=[
            node("A", 0, text="</text> <script>alert(6)"), node("B", 1)], link=[link("a", "b")])
        version.view("Diagram main")["title"] = 'T"><script>alert(5)</script>'
        self.put(version)
        path = self.file("hostile.md", "<iframe src='https://example.org'></iframe>\n\n"
                         "[data](data:text/html,x) <style>body{}</style>\n")
        return self.page("shop@v1", "--findings", path)

    def test_text_is_shown_and_nothing_runs(self):
        """V8.1: STV-027, STV-030, STV-036."""
        page = self.hostile()
        self.assertEqual(page.root.all("script", "iframe", "object", "embed", "base",
                                       "form", "link"), [])
        for node in page.root.walk():
            self.assertEqual([a for a in node.attrs if a.startswith("on")], [], node.tag)
        text = page["contract"].text()
        for shown in ("<script>alert(1)</script>", "bad link", "javascript:alert(2)", "plain",
                      "</pre><script>alert(3)</script>"):
            self.assertIn(shown, text)
        self.assertIn('<script>alert("cell")</script>', page["decide"].text())
        self.assertIn('T"><script>alert(5)</script>', page["flow"].text())
        self.assertIn("</text>", " ".join(
            t.text() for t in page["flow"].all("svg")[0].all("text")))
        self.assertIn("<iframe src='https://example.org'></iframe>", page["review"].text())
        self.assertIn("<style>body{}</style>", page["review"].text())
        self.assertIn('Orders <img src=x onerror="alert(1)">', page["header"].text())

    def test_only_https_and_internal_links(self):
        """V8.1: STV-036. Every link inside the page has its target."""
        page = self.hostile()
        links = [a.attrs["href"] for a in page.root.all("a") if "href" in a.attrs]
        self.assertIn("https://example.org/b", links)
        for link in links:
            self.assertRegex(link, r"^(https:|#)")
            if link.startswith("#"):
                self.assertIn(link[1:], page.ids)

    def test_page_loads_nothing(self):
        """V8.2: STV-029, STV-036. Images are data URIs; the style sheet names no address."""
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
        """V8.1: STV-030. Only the own style sheet, by its hash, and embedded images."""
        page = self.hostile()
        policies = [m.attrs["content"] for m in page.root.all("meta")
                    if m.attrs.get("http-equiv", "").lower() == "content-security-policy"]
        self.assertEqual(len(policies), 1)
        rules = {part.split()[0]: part.split()[1:]
                 for part in policies[0].split(";") if part.strip()}
        digests = [base64.b64encode(hashlib.sha256("".join(style.children).encode()).digest())
                   for style in page.root.all("style")]
        self.assertEqual(len(digests), 2)
        self.assertEqual(rules.pop("default-src"), ["'none'"])
        style_sources = rules.pop("style-src", None) or rules.pop("style-src-elem")
        self.assertEqual(style_sources, [f"'sha256-{d.decode()}'" for d in digests])
        self.assertEqual(rules.pop("font-src"), ["data:"])
        self.assertEqual(rules.pop("img-src"), ["data:"])
        for name, sources in rules.items():
            self.assertLessEqual(set(sources), {"'none'"}, name)
        self.assertEqual([n.tag for n in page.root.walk() if "style" in n.attrs], [])

    def test_ids_are_unique(self):
        """V8.1, V1.3: STV-024. Every id stands once, and each requirement has its own."""
        self.put(*chain())
        page = self.page("shop@v1", "core@v1", "pay@v1")
        self.assertEqual([i for i, nodes in page.ids.items() if len(nodes) > 1], [])
        for slug, prefix in (("shop", "SHO"), ("core", "COR"), ("pay", "PAY")):
            for n in (1, 2, 3):
                self.assertIn(f"{slug}.v1.{prefix}-00{n}", page.ids)

    def test_requirements_catalog_and_journeys_are_tables(self):
        """V8.5: STV-049, output.catalog."""
        self.put(Version())
        page = self.page("shop@v1")
        contract = page["contract"]
        found = {row[0]: row for row in rows(contract, ("ID", "Requirement", "Proof"))}
        self.assertEqual(sorted(found), ["SHO-001", "SHO-002", "SHO-003"])
        self.assertIn("The shop SHALL show the state of an order.", found["SHO-002"][1])
        self.assertIn("J1", found["SHO-002"][2])
        self.assertIn("Pay in shop", found["SHO-002"][2])
        steps = rows(contract, ("Step", "What happens"))
        self.assertEqual([row[0] for row in steps], ["J1.1", "J1.2"])
        self.assertIn("The buyer sees the state (SHO-002).", steps[1][1])
        proofs = tables(contract, ("Requirements", "Method", "Proof"))[0]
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
        """V8.5: output.catalog. A YAML catalog appears only as its text."""
        version = Version()
        del version.files["interfaces.toml"]
        version.files["interfaces.yaml"] = "message:\n  - id: a <b>\n    exit: 0\n"
        self.put(version)
        contract = self.page("shop@v1")["contract"]
        self.assertEqual(tables(contract, ("Entry", "Content")), [])
        self.assertIn("message:\n  - id: a <b>\n    exit: 0",
                      "\n".join(p.raw() for p in contract.all("pre")))

    def test_only_marked_parts_are_folded(self):
        """V8.6: STV-051. Catalog and overview have a named fold."""
        self.put(Version())
        page = self.page("shop@v1")
        for part in ("header", *PARTS, "selection"):
            inner = [d for d in page[part].all("details") if part != "look"]
            self.assertEqual(inner, [], part)
            self.assertIsNone(page[part].inside("details"), part)
        for text, label in (("# Catalog of shop: a comment", "interface catalog"),
                            ("Background of shop.", "overview")):
            fold = page["contract"].deepest(text).inside("details")
            self.assertIsNotNone(fold, text)
            self.assertIn(label, fold.all("summary")[0].text().lower())
        for text in ("The shop SHALL accept an order.", "stores nothing.", "The buyer pays"):
            self.assertIsNone(page["contract"].deepest(text).inside("details"), text)

    def test_cells_carry_the_name_of_their_column(self):
        """V8.5 (the part a program can check): STV-050."""
        self.put(*chain())
        page = self.page("shop@v1", "pay@v1")
        checked = 0
        for columns in (*COLUMNS, ("ID", "Requirement", "Proof"), ("Step", "What happens"),
                        ("Risk", "Level", "Response", "Contract"), ("Entry", "Content")):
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
        """V8.7: STV-018. UTF-8 and \\n whatever the environment says; nothing is written."""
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
        self.assertIn(version.short, Page(outputs[0])["header"].text())
        self.assertEqual(status(), before)

    def test_unknown_version(self):
        """V8.8: STV-019, message page.unknown. No page, also when others exist."""
        self.put(Version())
        for name in ("shop@v2", "nothing@v1"):
            self.assertNoPage(self.tool("shop@v1", name), (
                f"error: spec-page: {name} does not exist; fix: name a version in docs/specs/"))

    def test_draft_with_an_error_gives_the_finding(self):
        """V8.8, V3: STV-019. The finding of check-specs in place of the page."""
        version = Version()
        version.promises = [("Something.", "`SHO-099`")]
        self.put(version)
        lines = [x for x in self.check().stdout.splitlines() if "summary.md:" in x]
        self.assertEqual(len(lines), 1, "one finding of check-specs")
        self.assertNoPage(self.tool("shop@v1"), lines[0])
        (version.write(self.repo) / "requirements.md").unlink()
        self.assertNoPage(self.tool("shop@v1"), None)

    def test_usage_errors(self):
        """V8.8: STV-017, command spec-page: exit 2 and no page."""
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
        """V8.9: STV-046. Five versions with 100 requirements each within 10 seconds."""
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
