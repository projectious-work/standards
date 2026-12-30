# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Acceptance tests of standards-contract-review@v4: the parts that the reader operates.

Journeys V10, V11 (what stands in the HTML), V12, and what v3 changes in V6 and V7. The tests
know only the contract and run `check-specs` and `spec-page` as a subprocess. What needs a
browser is in browser/operated_page.js. A wrong version is one of many in one repository, each
with a slug of its own, so that a few runs of `check-specs` answer all cases of a test.
"""
import base64, hashlib, json, os, re, shutil, sys, tomllib, unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import REPO, run
from test_review_acceptance import (  # noqa: F401 - unittest calls setUpModule
    PARTS, TOOL, TRANSLATED, Case, Version, freeze_text, rows, setUpModule, sha, svg, table)

OPTIONAL = ("interaction", "flags", "tuning", "backlog")
OPERATED = {"interaction": "prototype", "flags": "flags", "tuning": "tuner",
            "backlog": "priority"}
COLUMNS = ("Now", "Next", "Later", "Not")
SELECTION = ("Question to the contract", "Answer", "Parts of the page")
PREFIX = """\
for (const name of ["RTCPeerConnection", "webkitRTCPeerConnection", "mozRTCPeerConnection"]) \
delete window[name];
delete ({}).__proto__.__lookupGetter__("__proto__").call(document).__proto__.execCommand;
for (const n of [window.navigator, window.clientInformation]) if (n) delete n.__proto__.clipboard;
"""
FRAME = (
    "The prototype runs in a sealed frame: it can neither read nor change this page, and the "
    "browser stops it from loading or sending files. Some browsers still let it contact an "
    "address, so a reviewer has to read its program first. It explains the contract; where they "
    "differ, the contract applies.")
NO_SCRIPT = ("This is the proposal. To change it, open the page where scripts may run, or write "
             "your changes in your own words.")
UNCHANGED = "You changed nothing so far. If the proposal is fine, you need no text: just approve."
NOT_SAVED = "Nothing is saved or sent. When you close the page, your choices are gone."
UNUSED = "This file has no effect: the question 'tuning' is not answered with yes."
KEEP = "I keep the proposal. This text alone is no approval."
OTHER_WORDS = ("another key, start value, label of an item, or column of the board than the "
               "original in section {}")
FIXES = {
    "summary": "follow the format of summary.md",
    "values": "correct the file",
    "prototype": "put styles and the program into the files of the view",
    "views": "correct the view or the answer",
    "view-file": "correct the entry or the file",
    "answers": "answer each question of the rulebook"}

PROTOTYPE = {
    "undo.html": '<p>Notes</p>\n<p id="state">waiting</p>\n<p id="count">0</p>\n'
                 '<button type="button">Delete</button>\n',
    "undo.css": "body { margin: 1rem; }\n#state { color: #123456; }\n",
    "undo.js": """\
let messages = 0;
addEventListener("message", (event) => {
  if (event.source !== parent) return;
  messages += 1;
  document.getElementById("state").textContent = JSON.stringify(event.data);
  document.getElementById("count").textContent = String(messages);
});
"""}


# ---------- fixtures ----------

class Raw(str):
    """A value that stands in the TOML file exactly like this."""


def toml(value):
    if isinstance(value, Raw):
        return str(value)
    if isinstance(value, dict):
        return "{ " + ", ".join(f"{k} = {toml(v)}" for k, v in value.items()) + " }"
    return json.dumps(value, ensure_ascii=False)


def switch(name, key, starts="off", **more):
    return dict(name=name, text=f"What {name} does.", key=key, starts=starts,
                removed="After the spring", images=("off", "on")) | more


def number(name="Time", start=6, **more):
    return dict(id="time", name=name, kind="number", start=start, least=2, most=15,
                step=1) | more


def text_value(name="Text", start="Hello", **more):
    return dict(id="words", name=name, kind="text", start=start, longest=60) | more


class Operated(Version):
    """A valid concept with all four operated parts; `answers` says which are there."""

    def __init__(self, slug="notes", prefix="NOT", n=1, parts=OPTIONAL):
        super().__init__(slug, "concept", prefix, n)
        self.answers.update({question: True for question in parts})
        if "flags" in parts:
            self.screen("off", show=True)
            self.screen("on")
        self.switches = [
            switch("Undo bar", "undo-bar", "on", text="A bar brings a note back."),
            switch("Trash can", "trash", "off", removed="Once the time is decided")]
        self.values = [
            dict(id="undo-text", name="Text of the bar", kind="text",
                 start="\u201c{note}\u201d deleted", longest=60,
                 hint="{note} stands for the title."),
            dict(id="undo-time", name="How long the bar stays", kind="number", start=6, least=2,
                 most=15, step=1, unit="seconds")]
        self.examples = [
            dict(name="Short title", text="{undo-text}", fill={"note": "Shopping list"}),
            dict(name="In the help text", text="Choose Undo within {undo-time} seconds.")]
        self.tasks = [("Delete at once", "The core", "Now"), ("Show the bar", "Safety", "Now"),
                      ("Keyboard use", "Promised", "Now"), ("Empty the bin", "Wanted", "Next"),
                      ("Several at a time", "Asked often", "Later"),
                      ("Play a sound", "One request", "Not")]
        self.top = ["schema = 1"]
        if "interaction" in parts:
            self.prototype()
        self.lines = {}   # sections of the summary set by hand

    def prototype(self, name="undo", title="Prototype", **more):
        for file, content in PROTOTYPE.items():
            self.files["design/" + file.replace("undo", name)] = content
        self.files[f"design/{name}-still.svg"] = svg("still")
        self.views.append({
            "kind": "prototype", "title": title, "file": f"design/{name}.html",
            "style": f"design/{name}.css", "script": f"design/{name}.js",
            "still": f"design/{name}-still.svg", "caption": "A note comes back.",
            "alt": "A list of notes and a bar."} | more)

    def switch_text(self, switches=None):
        out = []
        for s in self.switches if switches is None else switches:
            items = s.get("items", [f"Key: `{s['key']}`", f"Starts: {s['starts']}",
                                    f"Removed: {s['removed']}"])
            images = [i if "/" in i else f"design/{i}.svg" for i in s["images"]]
            out += [f"### {s['name']}", s["text"],
                    *(f"![{s['name']} {i}](" + path + ")" for i, path in enumerate(images)),
                    "\n".join(f"- {item}" for item in items)]
        return "\n\n".join(line for line in out if line)

    def sections(self):
        out = []
        for question, name, text in (
                ("flags", "Switches", self.switch_text()),
                ("backlog", "Order of work", table(("Task", "Why", "Proposal"), self.tasks))):
            if name in self.lines or self.answers.get(question) is True:
                out.append(("What it looks like", name, self.lines.get(name, text)))
        return [s for s in out if s[2] is not None]

    def summary(self, **more):
        return super().summary(**{"more": self.sections(), **more})

    def values_text(self):
        out = list(self.top)
        for sort, entries in (("value", self.values), ("example", self.examples)):
            for entry in entries:
                out += ["", f"[[{sort}]]"] + [f"{k} = {toml(v)}" for k, v in entry.items()]
        return "\n".join(out) + "\n"

    def build(self):
        if self.answers.get("tuning") is True:
            self.files.setdefault("values.toml", None)
        made = super().build()
        if "values.toml" in made and made["values.toml"] is None:
            made["values.toml"] = self.values_text()
        return {k: v for k, v in made.items() if v is not False}

    def program(self):
        return self.files["design/undo.js"]


def quiet(slug="notes", prefix="NOT", **more):
    """The same version with none of the four optional questions answered."""
    return Operated(slug, prefix, parts=(), **more)


def with_parts(*questions):
    """A maker of versions with these parts only: fewer files, so a faster check."""
    return lambda slug, prefix: Operated(slug, prefix, parts=questions)


def fingerprint(place):
    text, spec = freeze_text(place), (place / "SPEC.toml").read_bytes()
    return sha(text.replace(sha(spec), sha(spec.replace(b'"draft"', b'"frozen"'))))


def choices(page):
    """The lines of the text of STV-078, empty lines left out."""
    text = "My choices for"
    total = page["decide"].raw().count(text)
    field = [n for n in page["decide"].walk() if total and n.raw().count(text) == total]
    return [line.strip() for line in field[-1].raw().split("\n") if line.strip()] \
        if field else []


def head_lines(version, place):
    return [f"My choices for {version.name}", f"Fingerprint: {fingerprint(place)}"]


SWITCH_LINES = ["Switches", "- Undo bar: starts on (as proposed)",
                "- Trash can: starts off (as proposed)"]
VALUE_LINES = ["Texts and values",
               "- Text of the bar: \u201c{note}\u201d deleted (as proposed)",
               "- How long the bar stays: 6 seconds (as proposed)"]
TASK_LINES = ["Order of work (as proposed)",
              "- Now: Delete at once; Show the bar; Keyboard use", "- Next: Empty the bin",
              "- Later: Several at a time", "- Not: Play a sound"]


def policy(page):
    """The Content Security Policy of the page as {directive: sources}."""
    found = [m for m in page.root.all("meta")
             if m.attrs.get("http-equiv", "").lower() == "content-security-policy"]
    if len(found) != 1:
        raise AssertionError(f"{len(found)} policies")
    parts = [part.split() for part in found[0].attrs["content"].split(";") if part.strip()]
    rules = {part[0]: part[1:] for part in parts}
    if len(rules) != len(parts):
        raise AssertionError("a directive stands twice")
    return rules


def digest(text):
    return f"'sha256-{base64.b64encode(hashlib.sha256(text.encode()).digest()).decode()}'"


def inner(page, tag):
    return ["".join(n.children) for n in page.root.all(tag)]


class OperatedCase(Case):
    def setUp(self):
        """No specification and the rulebook of the bundle. These tests commit nothing and
        change no other file, so this takes the place of a reset by Git."""
        self.repo = TOOL["repo"]
        shutil.rmtree(self.repo / "docs/specs", ignore_errors=True)
        self.rulebook = self.repo / "standards/review-parts.toml"
        self.addCleanup(self.rulebook.write_bytes, self.rulebook.read_bytes())

    def sample(self, *args):
        """The version `Operated()` and its page, which is made once for all tests."""
        self.put(Operated())
        key = ("page", TOOL["tmp"], *args)
        if key not in TOOL:
            TOOL[key] = self.page("notes@v1", *args)
        return TOOL[key]

    def finding(self, result, kind, version, file, detail):
        """The message word for word on stdout, and exit 1; `detail` is a pattern."""
        self.assertRegex(result.stdout, re.compile(
            rf"^error: {re.escape(version.where)}/{re.escape(file)}: {detail}; "
            rf"fix: {re.escape(FIXES[kind])} \(SPL-\d{{3}}\)$", re.M))
        self.assertEqual(result.returncode, 1)

    def cases(self, kind, file, cases, make=Operated):
        """Write one version for each change, run the check, and look for each finding.
        A version without a change must have none. Some copies of the repository share the
        versions, because their checks can run at the same time."""
        roots = [TOOL["tmp"] / f"twin-{i}" for i in range(4)]
        for root in roots:
            if not root.exists():
                shutil.copytree(self.repo, root, symlinks=True)
            shutil.rmtree(root / "docs/specs", ignore_errors=True)
        versions = []
        for i, (detail, change) in enumerate((("", lambda v: None), *cases)):
            version = make(f"case-{i}", f"C{chr(65 + i // 26)}{chr(65 + i % 26)}")
            after = change(version)
            place = version.write(roots[i % 4])
            if callable(after):
                after(place)
            versions.append((version, detail))
        with ThreadPoolExecutor(4) as pool:
            results = list(pool.map(lambda root: run(
                root / "scripts/standards.py", "check-specs", cwd=root), roots))
        for i, (version, detail) in enumerate(versions):
            result = results[i % 4]
            with self.subTest(finding=detail or "none: the version that is not changed"):
                if detail:
                    self.finding(result, kind, version, file, detail)
                else:
                    self.assertNotIn(version.where + "/", result.stdout)

    def assertAccepted(self, *versions):
        self.put(*versions)
        result = self.check()
        for version in versions:
            with self.subTest(version=version.name):
                self.assertNotIn(version.where + "/", result.stdout)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def rulebook_without(self, *questions):
        """Take questions and their parts out of the rulebook of the bundle."""
        text = self.rulebook.read_text()
        head, *entries = re.split(r"(?m)^(?=\[\[)", text)
        data = tomllib.loads(text)
        self.assertLessEqual(set(OPTIONAL), {q["id"] for q in data["question"]})
        self.assertLessEqual(set(OPERATED.values()), {b["id"] for b in data["block"]})
        self.assertFalse(set(OPTIONAL) & set(data["reasons"]))
        gone = {("question", q) for q in questions} | {
            ("block", OPERATED[q]) for q in questions}
        keep = []
        for entry in entries:
            (sort, (item,)), = tomllib.loads(entry).items()
            if (sort, item["id"]) not in gone:
                keep.append(entry)
        self.assertEqual(len(entries) - len(keep), len(gone))
        self.rulebook.write_text(head + "".join(keep))


# ---------- V10 The reader operates the page ----------

class ProposalTest(OperatedCase):
    def test_the_parts_stand_among_the_essentials(self):
        """V10.1: STV-021, STV-045, STV-053, STV-072. In the order of the rulebook."""
        self.assertAccepted(Operated())
        page = self.sample()
        order = ["changes", "look", "prototype", "open", "risks", "flags", "tuner", "priority",
                 "decide"]
        sections = [n.attrs.get("id") for n in page.root.all("section")]
        self.assertEqual(sections[:9], order)
        names = PARTS | {"prototype": "Prototype to try", "flags": "Switches",
                         "tuner": "Set texts and values", "priority": "Order of work"}
        linked = [a.attrs.get("href") for a in page.root.all("nav")[0].all("a")]
        self.assertEqual(linked[:9], [f"#{part}" for part in order])
        for i, part in enumerate(order, 1):
            self.assertEqual(page[part].all("h1", "h2", "h3")[0].text(), f"{i} {names[part]}")
            self.assertIsNone(page[part].inside("details"))

    def test_prototype_shows_its_still_picture(self):
        """V10.1, V10.7: STV-022, STV-073, STV-074. The frame is not there before Start."""
        page = self.sample()
        part = page["prototype"]
        image, = part.all("img")
        self.assertEqual(image.attrs["alt"], "A list of notes and a bar.")
        self.assertEqual(image.attrs["src"], "data:image/svg+xml;base64,"
                         + base64.b64encode(svg("still").encode()).decode())
        self.assertIn(FRAME, part.text())
        self.assertIn("A note comes back.", part.text())
        self.assertEqual(page.root.all("iframe", "object", "embed"), [])

    def test_switches(self):
        """V10.1, V10.7: STV-075, STV-079. Off before on, the start value, and the end."""
        part = self.sample()["flags"]
        self.assertEqual([i.attrs["alt"] for i in part.all("img")],
                         ["Undo bar 0", "Undo bar 1", "Trash can 0", "Trash can 1"])
        source = ["data:image/svg+xml;base64," + base64.b64encode(svg(n).encode()).decode()
                  for n in ("off", "on")]
        self.assertEqual([i.attrs["src"] for i in part.all("img")], source * 2)
        first, second = part.text().split("Trash can", 1)
        self.assertOrder(first, "Undo bar", "A bar brings a note back.")
        self.assertRegex(first, r"(?i)\bstarts:? on\b")
        self.assertRegex(first, r"Removed:? After the spring")
        self.assertRegex(second, r"(?i)\bstarts:? off\b")
        self.assertRegex(second, r"Removed:? Once the time is decided")

    def test_values_and_examples(self):
        """V10.1: STV-076, format values. Names, hints, and every example with the values."""
        part = self.sample()["tuner"]
        for text in ("Text of the bar", "{note} stands for the title.",
                     "How long the bar stays", "6 seconds"):
            self.assertIn(text, part.text())
        self.assertOrder(part.text(), "Short title", "\u201cShopping list\u201d deleted",
                         "In the help text", "Choose Undo within 6 seconds.")

    def test_filling_happens_in_two_passes(self):
        """V10.1: STV-076, format values, `filling` and `unknown`."""
        version = Operated(parts=("tuning",))
        version.values = [text_value(start="{word} and {time} and {else}"),
                          number(start=7)]
        version.examples = [dict(name="Sample", text="<{words}|{time}|{word}>",
                                 fill={"word": "{other} {time}", "other": "wrong"})]
        self.assertAccepted(version)
        self.assertIn("<{other} {time} and {time} and {else}|7|{other} {time}>",
                      self.page("notes@v1")["tuner"].text())

    def test_numbers_are_decimal_numbers(self):
        """V10.1: STV-076, STV-078. No exponent and no zeros at the end."""
        version = Operated(parts=("tuning",))
        version.values = [
            number("Price", Raw("1.50"), id="a", least=0, most=9, step=0.25, unit="euros"),
            number("Whole", Raw("2.0"), id="b"),
            number("Big", Raw("1e1"), id="c"),
            number("Small", Raw("1e-5"), id="d", least=0, most=1, step=Raw("1e-5")),
            number("Tenth", 0.3, id="e", least=0, most=1, step=0.1),
            number("Below", Raw("-0.50"), id="f", least=-1, most=0, step=0.5)]
        version.examples = [dict(name="All", text="[{a};{b};{c};{d};{e};{f}]")]
        self.assertAccepted(version)
        page = self.page("notes@v1")
        self.assertIn("[1.5;2;10;0.00001;0.3;-0.5]", page["tuner"].text())
        self.assertEqual(choices(page)[2:-1], ["Texts and values", *(
            f"- {name} (as proposed)" for name in (
                "Price: 1.5 euros", "Whole: 2", "Big: 10", "Small: 0.00001", "Tenth: 0.3",
                "Below: -0.5"))])

    def test_order_of_work(self):
        """V10.1: STV-077. Four columns, the tasks of each in the order of the table."""
        version = Operated()
        version.tasks.insert(0, ("Print it", "Rarely", "Not"))
        self.put(version)
        page = self.page("notes@v1")
        for task, why, _ in version.tasks:
            self.assertIn(task, page["priority"].text())
            self.assertIn(why, page["priority"].text())
        self.assertOrder(page["priority"].text(), "Now", "Delete at once", "Show the bar",
                         "Keyboard use", "Next", "Empty the bin", "Later", "Several at a time",
                         "Not", "Print it", "Play a sound")
        self.assertIn("- Not: Print it; Play a sound", choices(page))

    def test_choices_as_text(self):
        """V10.1: STV-078, format choices. The exact lines of the proposal, at the end."""
        version = Operated()
        page, place = self.sample(), self.repo / version.where
        self.assertEqual(choices(page), [*head_lines(version, place), *SWITCH_LINES,
                                         *VALUE_LINES, *TASK_LINES, KEEP])
        self.assertIn(fingerprint(place), page["contract"].text())
        text = page["decide"].text()
        self.assertOrder(text, "Each payment in notes costs a little.", "My choices for", KEEP)
        for notice in (UNCHANGED, NOT_SAVED):
            self.assertIn(notice, text)

    def test_each_part_links_to_the_choices(self):
        """V10.1: STV-072. The link leads into the part `decide`."""
        page = self.sample()
        for part in ("flags", "tuner", "priority"):
            targets = [page[a.attrs["href"][1:]] for a in page[part].all("a")
                       if a.attrs.get("href", "").startswith("#")]
            self.assertTrue(any(page["decide"] in t.up() for t in targets), part)

    def test_groups_that_are_not_there(self):
        """V10.1: STV-078. Only the parts of the version; none for a prototype alone."""
        for question, lines in (("flags", SWITCH_LINES), ("tuning", VALUE_LINES),
                                ("backlog", TASK_LINES)):
            with self.subTest(question):
                version = Operated(parts=(question,))
                place = version.write(self.repo)
                page = self.page("notes@v1")
                self.assertEqual(choices(page), [*head_lines(version, place), *lines, KEEP])
                self.assertEqual(set(OPERATED.values()) & set(page.ids), {OPERATED[question]})
        self.put(Operated(parts=("interaction",)))
        page = self.page("notes@v1")
        self.assertIn("prototype", page.ids)
        self.assertNotIn("My choices for", page.root.raw())
        self.assertNotIn(NOT_SAVED, page.root.text())

    def test_empty_column(self):
        """V10.1: STV-078. A column without a task stands there with nothing."""
        version = Operated(parts=("backlog",))
        version.tasks = [(f"Task {i}", "x", "Now") for i in range(1, 6)]
        self.assertAccepted(version)
        self.assertEqual(choices(self.page("notes@v1"))[3:-1], [
            "- Now: Task 1; Task 2; Task 3; Task 4; Task 5", "- Next: nothing",
            "- Later: nothing", "- Not: nothing"])

    def test_two_versions_on_one_page(self):
        """V10.8: STV-021, STV-078. One block for each with its fingerprint, in the order of
        the arguments, and an empty line in between; none for a version without such a part."""
        first, second = Operated(), Operated("bin", "BIN", parts=("flags", "tuning"))
        third, fourth = Version(), Operated("demo", "DEM", parts=("interaction",))
        self.put(first, second, third, fourth)
        page = self.page("bin@v1", "shop@v1", "demo@v1", "notes@v1")
        places = [self.repo / v.where for v in (second, first)]
        self.assertEqual(choices(page), [
            *head_lines(second, places[0]), *SWITCH_LINES, *VALUE_LINES, KEEP,
            *head_lines(first, places[1]), *SWITCH_LINES, *VALUE_LINES, *TASK_LINES, KEEP])
        self.assertRegex(page["decide"].raw(), KEEP + r"[ \t]*\n[ \t]*\nMy choices for notes@v1")
        for part in ("flags", "tuner"):
            self.assertOrder(page[part].text(), "Concept bin@v1", "Concept notes@v1")
        self.assertOrder(page["prototype"].text(), "Concept demo@v1", "Concept notes@v1")
        self.assertEqual([i for i, nodes in page.ids.items() if len(nodes) > 1], [])
        self.assertEqual(len(page.root.all("script")), 1)

    def test_sentence_for_a_page_without_scripts(self):
        """V10.7: STV-079. Only where something can be changed."""
        self.assertIn(NO_SCRIPT, self.sample().root.text())
        self.put(Version())
        self.assertNotIn(NO_SCRIPT, self.page("shop@v1").root.text())

    def test_contract_holds_values_and_program(self):
        """V10.1: STV-024, STV-051. Both as text and folded, before the overview."""
        version, page = Operated(), self.sample()
        contract = page["contract"]
        self.assertNotIn(UNUSED, page.root.text())
        places = []
        for text in (version.files["interfaces.toml"], version.values_text(),
                     version.program()):
            holder = contract.deepest(" ".join(text.split()))
            self.assertIsNotNone(holder, text)
            fold = holder.inside("details")
            self.assertIsNotNone(fold, text)
            self.assertTrue(fold.all("summary")[0].text())
            self.assertIn(text.strip(), fold.raw())
            places.append(contract.raw().index(text.strip()))
        places.append(contract.raw().index("Background of notes."))
        self.assertEqual(places, sorted(places))
        for name in ("undo.html", "undo.css"):
            self.assertIn(" ".join(PROTOTYPE[name].split()), page.root.text(), name)


# ---------- V6, V7: frozen versions, changes, and translations ----------

class FrozenAndTranslatedTest(OperatedCase):
    def test_frozen_version(self):
        """V6.4, V10.1: STV-017, STV-020, STV-078. The same parts as in the draft."""
        version = Operated()
        place = version.write(self.repo, freeze=True)
        self.assertNotIn(version.where + "/", self.check().stdout)
        page = self.page("notes@v1")
        self.assertEqual(choices(page)[:2], [
            "My choices for notes@v1",
            f"Fingerprint: {sha((place / 'FREEZE.sha256').read_bytes())}"])
        self.assertEqual(choices(page)[2:], [*SWITCH_LINES, *VALUE_LINES, *TASK_LINES, KEEP])

    def test_questions_that_a_frozen_version_was_not_asked(self):
        """V6.4: STV-038, STV-067. `not asked` when frozen, `not answered` in a draft."""
        self.put(Version(), freeze=True)
        self.put(quiet())
        for name, word in (("shop@v1", "not asked"), ("notes@v1", "not answered")):
            found = rows(self.page(name)["selection"], SELECTION)
            self.assertEqual(len(found), 19, name)
            self.assertEqual([r[0] for r in found if r[1].lower() == word], [
                "Does one have to feel a movement or an interaction to judge it?",
                "Can something be switched on and off?",
                "Are you to choose a text or a number yourself?",
                "Are there five or more tasks to put in order?"])

    def test_frozen_version_with_errors(self):
        """V6.4: STV-031, STV-038. No finding, and a page that says what is missing."""
        version = Operated()
        version.switches[0]["images"] = ("off",)
        version.tasks[0] = ("Delete at once", "The core", "Soon")
        version.files["values.toml"] = False
        self.put(version, freeze=True)
        self.assertNotIn(version.where + "/", self.check().stdout)
        page = self.page("notes@v1")
        self.assertIn("notes@v1 was frozen before this part was required.",
                      page["tuner"].text())
        self.assertIn("The notes SHALL accept an order.", page["contract"].text())

    def test_new_files_are_listed_as_changed(self):
        """V6.1: STV-023. `values.toml` and the program are files of the version."""
        old, new = Operated(), Operated(n=2)
        old.write(self.repo, freeze=True)
        new.values[1]["start"] = 7
        new.files["design/undo.js"] += "// faster\n"
        new.files["CHANGES.md"] = "Changed files: `values.toml`, `design/undo.js`.\n"
        new.write(self.repo)
        text = self.page("notes@v2")["wording"].text(skip=("details",))
        for name in ("values.toml", "design/undo.js"):
            self.assertIn(name, text)
        self.assertNotIn("undo.css", text)

    GERMAN = {"Undo bar": "Leiste", "Trash can": "Papierkorb", "Delete at once": "Sofort",
              "Show the bar": "Zeigen"}

    def german(self, version, change=lambda text: text):
        """Names and texts translated; the words that a format fixes stay."""
        name = lambda text: self.GERMAN.get(text, text)
        switches = [s | {"name": name(s["name"]), "text": "Bringt Notizen.",
                         "removed": "Im Sommer"} for s in version.switches]
        tasks = [(name(task), "Grund", column) for task, _, column in version.tasks]
        more = [("What it looks like", "Schalter", version.switch_text(switches)),
                ("What it looks like", "Reihenfolge",
                 table(("Aufgabe", "Warum", "Vorschlag"), tasks))]
        return self.file("de.md", change(version.translation(more=more)))

    def test_translation(self):
        """V7.2, V10.10: STV-026, format choices. Translated names of switches and tasks,
        everything else of the choices in English, and values in the original."""
        version, = self.put(Operated())
        page = self.page("notes@v1", "--translation", f"notes@v1:de={self.german(version)}")
        for part, text in (("flags", "Papierkorb"), ("flags", "Bringt Notizen."),
                           ("priority", "Sofort")):
            self.assertEqual(page[part].deepest(text).lang(), "de", text)
            self.assertIn(TRANSLATED, page[part].text())
        self.assertRegex(page["flags"].text(), r"Removed:? Im Sommer")
        holder = page["tuner"].deepest("How long the bar stays")
        self.assertEqual(holder.lang(), "en")
        names = [line.replace("Undo bar", "Leiste").replace("Trash can", "Papierkorb")
                 .replace("Delete at once", "Sofort").replace("Show the bar", "Zeigen")
                 for line in (*SWITCH_LINES, *VALUE_LINES, *TASK_LINES)]
        self.assertEqual(choices(page)[2:], [*names, KEEP])

    def test_translation_with_other_words(self):
        """V10.10, V7.3: STV-026, message page.translation. No page."""
        version, = self.put(Operated())
        good = self.german(version)
        self.assertEqual(self.tool("notes@v1", "--translation", f"notes@v1:de={good}")
                         .returncode, 0)
        for section, old, new in (
                (4, "Starts: off", "Starts: on"), (4, "Starts: off", "Beginnt: off"),
                (4, "Starts: off", "Starts: aus"), (4, "Key: `trash`", "Key: `papierkorb`"),
                (4, "Key: `trash`", "Name: `trash`"),
                (4, "Removed: Im Sommer", "Entfernt: Im Sommer"),
                (5, "| Grund | Next |", "| Grund | Danach |"),
                (5, "| Grund | Next |", "| Grund | Later |")):
            with self.subTest(new=new):
                def change(text, old=old, new=new):
                    self.assertIn(old, text)
                    return text.replace(old, new, 1)
                path = self.german(version, change)
                self.assertNoPage(self.tool("notes@v1", "--translation", f"notes@v1:de={path}"),
                                  f"error: spec-page: {path}: {OTHER_WORDS.format(section)}; "
                                  "fix: translate summary.md section by section and keep its "
                                  "images and citations")

    def test_tables_beside_the_board(self):
        """STV-024, STV-026, STV-077. Another table stays, and the board is found by its
        place also in a translation."""
        version = Operated(parts=("backlog",))
        board, other = table(("Task", "Why", "Proposal"), version.tasks), "| {} | B | C |\n"
        first = other.format("A") + "|---|---|---|\n" + other.format("one")
        version.lines["Order of work"] = f"{first}\n{board}\n" + first.replace("one", "two")
        self.assertAccepted(version)
        page = self.page("notes@v1")
        self.assertEqual(choices(page)[2:-1], TASK_LINES)
        for cell in ("one", "two"):
            self.assertIn(cell, page["priority"].text())
        text = version.lines["Order of work"].replace("Task | Why", "Aufgabe | Warum")
        more = [("What it looks like", "Reihenfolge", text)]
        good = self.file("de.md", version.translation(more=more))
        page = self.page("notes@v1", "--translation", f"notes@v1:de={good}")
        self.assertEqual(choices(page)[2:-1], TASK_LINES)
        bad = self.file("bad.md", version.translation(
            more=[("What it looks like", "Reihenfolge", text.replace("| Now |", "| Jetzt |"))]))
        self.assertNoPage(self.tool("notes@v1", "--translation", f"notes@v1:de={bad}"),
                          f"error: spec-page: {bad}: {OTHER_WORDS.format(4)}; fix: translate "
                          "summary.md section by section and keep its images and citations")

    def test_switch_with_text_captures(self):
        """STV-075. A text capture is a screen as well."""
        version = Operated(parts=("flags",))
        version.files["design/plain.txt"] = "$ notes list\nno colors\n"
        version.views.append(dict(kind="screen", title="Plain", file="design/plain.txt",
                                  caption="Without color.", alt="A list."))
        version.switches[0]["images"] = ("design/plain.txt", "on")
        self.assertAccepted(version)
        self.assertIn("no colors", self.page("notes@v1")["flags"].text())

    def test_frozen_prototype_with_missing_fields(self):
        """STV-038. A page all the same."""
        for field in ("title", "alt", "caption", "still"):
            with self.subTest(field):
                version = Operated(parts=("interaction",))
                version.views[-1].pop(field)
                self.put(version, freeze=True)
                self.assertIn("Start", self.page("notes@v1")["prototype"].text())

    def test_values_in_other_scripts(self):
        """STV-076. Spaces of other scripts, joined emoji, and a line break in an example."""
        version = Operated(parts=("tuning",))
        version.values[0]["start"] = "\u3000{note}\u00a0\U0001f469\u200d\U0001f4bb"
        version.examples[0]["text"] = "{undo-text}\nsecond line"
        self.assertAccepted(version)
        version.values[0].update(start="\U0001f600" * 6, longest=11)
        self.put(version)
        self.assertIn("start lies outside its limits", self.check().stdout)

    def test_values_without_effect(self):
        """Format values. Without an answer the file cannot clash with a switch."""
        version = Operated(parts=("flags",))
        version.values[0]["id"] = "trash"
        version.files["values.toml"] = version.values_text()
        self.assertAccepted(version)


# ---------- V11 The prototype stays in its frame ----------

class FrameTest(OperatedCase):
    def test_policy_of_the_page(self):
        """V11.1: STV-030, STV-074, policy.file, prototype.frame.prefix. The only scripts are
        the one of the page and, for each prototype, prefix and program in one piece."""
        spec = tomllib.loads((REPO / "docs/specs/standards-contract-review/v4/interfaces.toml")
                             .read_text(encoding="utf-8"))
        self.assertEqual(spec["prototype"]["frame"]["prefix"], PREFIX)
        self.assertEqual(spec["prototype"]["frame"]["notice"], FRAME)
        first, second = Operated(), Operated("demo", "DEM", parts=("interaction",))
        second.files["design/undo.js"] = "document.title = 'other';\n"
        second.files["design/undo.css"] = "p { color: #654321; }\n"
        self.put(first, second)
        page = self.page("notes@v1", "demo@v1")
        rules = policy(page)
        script, = inner(page, "script")
        self.assertEqual(sorted(rules.pop("script-src")), sorted(
            [digest(script), *(digest(PREFIX + v.program()) for v in (first, second))]))
        styles = set(rules.pop("style-src"))
        own = {digest(style) for style in inner(page, "style")}
        self.assertLessEqual(own, styles)
        self.assertEqual(len(styles - own), 2)
        for version in (first, second):
            css = version.files["design/undo.css"]
            forms = {digest(t) for t in (css, css.strip(), "\n" + css, "\n" + css + "\n")}
            self.assertEqual(len(styles & forms), 1, version.name)
        self.assertEqual(rules, {"default-src": ["'none'"], "img-src": ["data:"],
                                 "font-src": ["data:"], "base-uri": ["'none'"],
                                 "form-action": ["'none'"]})
        holder = next(m for m in page.root.all("meta") if "http-equiv" in m.attrs)
        nodes = list(page.root.walk())
        self.assertLess(nodes.index(holder), min(
            nodes.index(n) for n in page.root.all("script", "style")))

    def test_policy_without_a_prototype(self):
        """V11.3: STV-030, policy.file and policy.file_without_script."""
        self.put(Operated(parts=("flags",)), Version())
        page = self.page("notes@v1")
        rules = policy(page)
        self.assertEqual(rules.pop("script-src"), [digest(s) for s in inner(page, "script")])
        self.assertEqual(sorted(rules.pop("style-src")),
                         sorted(digest(s) for s in inner(page, "style")))
        plain = policy(self.page("shop@v1"))
        self.assertNotIn("script-src", plain)
        plain.pop("style-src")
        self.assertEqual(rules, plain)

    def test_hosted(self):
        """V11.4: STV-081, policy.hosted. Nothing but the policy of the page differs."""
        self.put(Version())
        meta = re.compile(r"<meta\b[^>]*content-security-policy[^>]*>", re.I)
        for make in (self.sample, lambda *args: self.page("shop@v1", *args)):
            with self.subTest(page="notes" if make == self.sample else "shop"):
                hosted, plain = make("--hosted"), make()
                self.assertEqual(policy(hosted), {
                    d: ["'none'"] for d in ("frame-src", "object-src", "base-uri",
                                            "form-action")})
                self.assertEqual(meta.sub("", hosted.source, count=1),
                                 meta.sub("", plain.source, count=1))
                self.assertNotEqual(hosted.source, plain.source)

    def test_usage_of_hosted(self):
        """V11.4: STV-081, command spec-page: exit 2 for `--hosted` twice or alone."""
        self.put(Version())
        for args in (("shop@v1", "--hosted"), ("--hosted", "shop@v1")):
            self.page(*args)
        for args in (("shop@v1", "--hosted", "--hosted"), ("--hosted",),
                     ("--hosted", "shop@v1", "--hosted"), ("shop@v1", "--hosted=yes")):
            with self.subTest(args=args):
                self.assertNoPage(self.tool(*args), None, code=2)

    def test_one_script_that_is_always_the_same(self):
        """V11.3: STV-030. None without an operated part, and no text of a version in it."""
        self.put(Version(), Operated("bin", "BIN", parts=("backlog",)),
                 Operated("demo", "DEM", parts=("interaction",)))
        found = []
        for page in (self.sample(), self.page("bin@v1"), self.page("demo@v1")):
            script, = inner(page, "script")
            found.append(script)
        self.assertEqual(len(set(found)), 1)
        self.assertTrue(found[0].strip())
        for text in ("undo-time", "Trash can", "Delete at once", "Shopping list", "notes@v1",
                     "messages += 1"):
            self.assertNotIn(text, found[0])
        plain = self.page("shop@v1")
        self.assertEqual(plain.root.all("script", "noscript", "iframe"), [])

    def test_hostile_text(self):
        """V11.5, V10.5, V8.1: STV-030, STV-036. Every text of an operated part is escaped."""
        evil = '</textarea></template></pre><script>alert("{}")</script>'
        version = Operated()
        version.switches[0].update(
            name='A <b onclick="x()">bar</b>', text=evil.format("switch"),
            removed="<i>never</i> & <img src=x onerror=x()>")
        version.values[0].update(name='"><script>alert(1)</script>', start=evil.format("x"),
                                 hint="<u>hint</u>")
        version.examples[0]["name"] = "<iframe src=x></iframe>"
        version.examples[0]["fill"]["note"] = "&lt;b&gt;"
        version.tasks[0] = ("<svg onload=x()>", evil.format("task"), "Now")
        version.files["design/undo.js"] = (
            'const a = "</textarea></template></pre><b id=out>&amp;</b>";\n')
        version.view("Prototype").update(title='T"><script>alert(5)</script>',
                                         alt='"><script>alert(6)</script>')
        self.assertAccepted(version)
        page = self.page("notes@v1")
        self.assertEqual(len(page.root.all("script")), 1)
        self.assertEqual(page.root.all("iframe", "object", "embed", "base", "link"), [])
        self.assertNotIn("out", page.ids)
        for node in page.root.walk():
            self.assertEqual([a for a in node.attrs if a.startswith("on") or a == "style"], [])
        for text in ('A <b onclick="x()">bar</b>', evil.format("switch"),
                     "<i>never</i> & <img src=x onerror=x()>"):
            self.assertIn(text, page["flags"].text())
        for text in ('"><script>alert(1)</script>', evil.format("x"), "<u>hint</u>",
                     "<iframe src=x></iframe>"):
            self.assertIn(text, page["tuner"].text())
        self.assertIn("<svg onload=x()>", page["priority"].text())
        self.assertIn(version.program().strip(), page["contract"].raw())
        lines = choices(page)
        self.assertIn('- A <b onclick="x()">bar</b>: starts on (as proposed)', lines)
        self.assertIn(f'- "><script>alert(1)</script>: {evil.format("x")} (as proposed)', lines)
        self.assertIn("- Now: <svg onload=x()>; Show the bar; Keyboard use", lines)
        self.assertIn(digest(PREFIX + version.program()), policy(page)["script-src"])

    def test_same_bytes(self):
        """V8.7: STV-018 for a page with operated parts."""
        first = self.sample().source
        for seed in ("1", "2"):
            self.assertEqual(self.page("notes@v1", env={"PYTHONHASHSEED": seed}).source, first)

    def test_elements_of_a_prototype(self):
        """V11.5: STV-073, message specs.prototype. Elements that the policy would block."""
        put = lambda text: lambda v: v.files.update({"design/undo.html": text})
        names = ("script", "style", "link", "meta", "base", "title", "iframe", "frame",
                 "object", "embed", "template")
        self.cases("prototype", "design/undo.html", [
            *((f"element '{name}' is not allowed", put(f"<p>a</p>\n<{name}>\n"))
              for name in names),
            (r"element '(?i:script)' is not allowed", put("<p>a<SCRIPT src=x></SCRIPT></p>")),
            ("attribute 'onclick' is not allowed", put('<p onclick="x()">a</p>')),
            (r"attribute '(?i:onpointerdown)' is not allowed", put("<p ONPOINTERDOWN=x>a</p>")),
            ("attribute 'style' is not allowed", put('<p style="color: red">a</p>'))],
            with_parts("interaction"))

    def test_style_and_program_of_a_prototype(self):
        """V11.5: STV-073, message specs.prototype."""
        for name, texts in (("undo.js", ("</script", "<!--")), ("undo.css", ("</style",))):
            put = lambda text, name=name: lambda v: v.files.update({
                f"design/{name}": f"/* {text}> */\n"})
            self.cases("prototype", f"design/{name}", [
                (f"contains '{re.escape(text)}'", put(text)) for text in texts] + [
                    (f"contains '(?i:{re.escape(texts[0])})'", put(texts[0].upper()))],
                with_parts("interaction"))
        version = Operated()
        version.files["design/undo.html"] = "<p>on style, &lt;script&gt;</p><svg></svg>\n"
        version.files["design/undo.js"] = "'<scr' + 'ipt>'; '<style>'; '-->';\n"
        self.assertAccepted(version)

    def test_view_of_a_prototype(self):
        """V11.5: STV-006, STV-056, STV-073, message specs.views."""
        def none(v):
            v.views[-1] = {"kind": "prototype", "none": "Nothing moves."}

        def no(answer):
            return lambda v: v.answers.update(interaction=answer)

        there = "a view of kind prototype is there, but question 'interaction' is "
        self.cases("views", "SPEC.toml", [
            ("no view of kind prototype, because question 'interaction' is answered with yes",
             lambda v: v.views.pop() and None),
            ("2 views of kind prototype, one is allowed",
             lambda v: v.prototype("second", "Second")),
            (there + "answered with no", no(False)),
            (there + "answered with no", no("Nothing moves.")),
            (there + "not answered", lambda v: v.answers.pop("interaction") and None),
            ("kind prototype (allows no none entry|has a none entry and a yes to "
             "'interaction')", none)], with_parts("interaction"))

    def test_fields_of_a_prototype(self):
        """V11.5: STV-037, STV-073, format view, message specs.view-file."""
        edit = lambda title, **fields: lambda v: v.view(title).update(fields)
        drop = lambda field: lambda v: v.view("Prototype").pop(field) and None
        own, screen = "view 'Prototype': ", "view 'Screen on': "
        prototype = lambda **fields: edit("Prototype", **fields)
        not_here = "field '{}' is not allowed here"
        self.cases("view-file", "SPEC.toml", [
            *((own + f"field '{f}' is missing", drop(f)) for f in ("script", "still")),
            (own + not_here.format("alternative"), prototype(alternative=True)),
            (own + not_here.format("before"),
             prototype(before="design/off.svg", before_alt="Old.")),
            *((screen + not_here.format(field), edit("Screen on", **{field: value}))
              for field, value in (("still", "design/off.svg"), ("height", 300),
                                   ("script", "design/undo.js"), ("style", "design/undo.css"))),
            (own + "field 'height' has the wrong type", prototype(height="440")),
            *((own + "field 'height' .*", prototype(height=n)) for n in (199, 901)),
            (own + r"design/undo\.css is none of .*\.html.*", prototype(file="design/undo.css")),
            (own + r"design/undo\.html is none of .*\.js.*",
             prototype(script="design/undo.html")),
            (own + r"design/undo\.js is none of .*\.css.*", prototype(style="design/undo.js")),
            (own + r"design/undo\.html is none of .*\.svg.*", prototype(still="design/undo.html")),
            *((own + r"design/gone\.\w+ does not exist", prototype(**{f: f"design/gone.{end}"}))
              for f, end in (("script", "js"), ("style", "css"), ("still", "png"))),
            (own + r"\.\./\.\./x\.js is outside the version", prototype(script="../../x.js")),
            (own + r"/etc/x\.css is outside the version", prototype(style="/etc/x.css"))],
            with_parts("interaction", "flags"))
        low, high = (with_parts("interaction")(*name) for name in (("low", "LOW"),
                                                                   ("high", "HIG")))
        low.view("Prototype")["height"] = 200
        high.view("Prototype")["height"] = 900
        del low.view("Prototype")["style"]
        self.assertAccepted(low, high)

    def test_files_of_a_prototype(self):
        """V11.5: STV-037, limits. 200,000 bytes together; no links; the still picture alone."""
        def size(total):
            def change(v):
                rest = sum(len(v.files[f"design/undo.{e}"].encode()) for e in ("html", "css"))
                v.files["design/undo.js"] = "//".ljust(total - rest, "x")
            return change

        def linked(name):
            def after(place):
                (place / name).rename(place / f"real-{Path(name).name}")
                os.symlink(f"../real-{Path(name).name}", place / name)
            return lambda v: after

        own = "view 'Prototype': "
        self.cases("view-file", "SPEC.toml", [
            (own + "the prototype has 200001 bytes, limit 200000", size(200001)),
            (own + r"design/undo-still\.svg has 1000001 bytes, limit 1000000",
             lambda v: v.files.update({"design/undo-still.svg": svg("x").ljust(1000001)})),
            (own + r"design/undo\.js is a link", linked("design/undo.js")),
            (own + r"design/undo\.css is a link", linked("design/undo.css")),
            (own + r"design/undo-still\.svg is a link", linked("design/undo-still.svg"))],
            with_parts("interaction"))
        full = Operated()
        size(200000)(full)
        self.assertAccepted(full)
        self.assertIn(digest(PREFIX + full.program()),
                      policy(self.page("notes@v1"))["script-src"])


# ---------- V12 An operated part is incomplete ----------

class IncompletePartTest(OperatedCase):
    def test_answers_and_sections(self):
        """V12.1: STV-054, STV-056, message specs.summary."""
        def text(name, value):
            return lambda v: v.lines.update({name: value})

        def unanswered(question):
            return lambda v: (v.lines.update({
                "Switches": v.switch_text(),
                "Order of work": table(("Task", "Why", "Proposal"), v.tasks)}),
                v.answers.pop(question)) and None

        def no(question):
            return lambda v: (unanswered(question)(v), v.answers.update({question: False})) \
                and None

        cases = []
        for question, name in (("flags", "Switches"), ("backlog", "Order of work")):
            cases += [
                (f"section '{name}' is missing, because question '{question}' is answered with "
                 "yes", text(name, None)),
                (f"section '{name}' is there, but question '{question}' is answered with no",
                 no(question)),
                (f"section '{name}' is there, but question '{question}' is not answered",
                 unanswered(question)),
                (f"section '{name}' is empty", text(name, ""))]
        self.cases("summary", "summary.md", cases, with_parts("flags", "backlog"))

    def test_wrong_place(self):
        """V12.1: STV-001. The new sections have their place in the order of the rulebook."""
        def swapped(v):
            v.sections = lambda: Operated.sections(v)[::-1]

        self.cases("summary", "summary.md", [
            ("section '(Switches|Order of work)' is in the wrong place", swapped)],
            with_parts("flags", "backlog"))

    def test_switches(self):
        """V12.1: STV-075, format flags, message specs.summary."""
        def edit(**fields):
            return lambda v: v.switches[1].update(fields)

        def items(*lines):
            return edit(items=["Key: `trash`", "Starts: off", "Removed: Soon"]
                        if not lines else list(lines))

        def count(n):
            return lambda v: setattr(v, "switches", [
                switch(f"Switch {i}", f"key-{i}") for i in range(n)])

        def rejected(v):
            v.screen("other", alternative=True)
            v.switches[1]["images"] = ("off", "other")

        def unlisted(v):
            v.files["design/more.svg"] = svg("more")
            v.switches[1]["images"] = ("off", "more")

        own = "switch 'Trash can': "
        place = " is missing or in the wrong place"
        key, starts, removed = "Key: `trash`", "Starts: off", "Removed: Later"
        self.cases("summary", "summary.md", [
            ("0 switches, one to eight are needed",
             lambda v: v.lines.update({"Switches": "Only text."})),
            ("9 switches, one to eight are needed", count(9)),
            (own + "no paragraph", edit(text="")),
            (own + "0 images, two are needed", edit(images=())),
            (own + "1 images, two are needed", edit(images=("off",))),
            (own + "3 images, two are needed", edit(images=("off", "on", "on"))),
            (own + "item 'Key'" + place, items(starts, removed)),
            (own + "item 'Starts'" + place, items(key, removed)),
            (own + "item 'Removed'" + place, items(key, starts)),
            (own + "item '(Key|Starts)'" + place, items(starts, key, removed)),
            (own + "item '.*'" + place, items(key, starts, removed, "Owner: me")),
            (own + "item '.*'" + place, items(key, starts, removed, removed)),
            *((own + f"'{k}' is no key", edit(key=k))
              for k in ("Trash", "9lives", "trash_can", "-a")),
            (own + "key 'undo-bar' is there twice", edit(key="undo-bar")),
            (own + "key 'undo-time' is there twice", edit(key="undo-time")),
            *((own + "'Starts' is not on or off", edit(starts=s)) for s in ("yes", "On", "true")),
            (r"design/other\.svg is an alternative", rejected),
            (r"design/more\.svg is not the file of a listed view", unlisted),
            (r"diagrams/main\.toml .*", edit(images=("off", "diagrams/main.toml")))],
            with_parts("flags", "tuning"))

    def test_tasks(self):
        """V12.1: STV-077, format priority, message specs.summary."""
        def tasks(n):
            return lambda v: setattr(v, "tasks", [(f"Task {i}", "x", "Now") for i in range(n)])

        def row(i, *cells):
            return lambda v: v.tasks.__setitem__(i, cells)

        def columns(*names):
            return lambda v: v.lines.update({"Order of work": table(names, [
                ("a", "b", "Now")] * 5)})

        self.cases("summary", "summary.md", [
            ("4 tasks, five to twenty are needed", tasks(4)),
            ("21 tasks, five to twenty are needed", tasks(21)),
            ("row 4: unknown column 'Soon'", row(3, "Empty the bin", "Wanted", "Soon")),
            ("row 1: unknown column 'now'", row(0, "Delete at once", "The core", "now")),
            ("task 'Show the bar' is there twice", row(4, "Show the bar", "x", "Later")),
            ("section 'Order of work' has an empty cell", row(1, "Show the bar", "", "Now")),
            ("section 'Order of work' has no table with the columns Task, Why, Proposal",
             columns("Task", "Why", "Column"))], with_parts("backlog"))

    def test_limits_that_are_kept(self):
        """V12.1, V12.2: STV-075, STV-076, STV-077. Both ends of each limit have no finding."""
        small, large = Operated("small", "SMA"), Operated("large", "LAR")
        small.switches = [switch("Only", "a")]
        small.tasks = [(f"Task {i}", "x", "Not") for i in range(5)]
        small.values, small.examples = [text_value(start="a", longest=1)], [
            dict(name="Only", text="{words}")]
        large.switches = [switch(f"Switch {i}", f"key-{i}-x") for i in range(8)]
        large.tasks = [(f"Task {i}", "x", COLUMNS[i % 4]) for i in range(20)]
        name, long_id = "n" * 60, "a" * 40
        large.values = [
            dict(id=long_id, name=name, kind="text", start="s" * 300, longest=300,
                 hint="h" * 120),
            number(name, 15, id="most", unit="u" * 20), number(name, 2, id="least"),
            number(name, 5, id="third", step=3),
            *(number(f"Value {i}", id=f"v{i}") for i in range(4))]
        every = "".join("{%s}" % v["id"] for v in large.values)
        large.examples = [dict(name=name, text=every.ljust(300, "."))] + [
            dict(name=f"Example {i}", text="x") for i in range(7)]
        self.assertAccepted(small, large)
        page = self.page("small@v1", "large@v1")
        self.assertEqual(len(page["flags"].all("img")), 18)
        self.assertEqual(len([x for x in choices(page) if x.startswith("- Switch ")]), 8)

    def test_file_of_the_values(self):
        """V12.2: STV-037, STV-056, STV-076, message specs.values about the whole file."""
        def file(content):
            return lambda v: v.files.update({"values.toml": content})

        def sized(n):
            return lambda v: v.files.update({
                "values.toml": v.values_text() + "#".ljust(n - len(
                    v.values_text().encode()), "x")})

        def link(v):
            def after(place):
                (place / "values.toml").rename(place / "real.toml")
                os.symlink("real.toml", place / "values.toml")
            return after

        def no(answer):
            return lambda v: (v.files.update({"values.toml": v.values_text()}),
                              v.answers.update(tuning=answer)) and None

        def count(sort, n):
            def change(v):
                if sort == "values":
                    v.values = [text_value(f"V{i}", id=f"v{i}") for i in range(n)]
                    v.examples = [dict(name="All", text="".join(
                        "{v%d}" % i for i in range(n)) or "x")]
                else:
                    v.examples = [dict(name=f"E{i}", text="{undo-text}{undo-time}")
                                  for i in range(n)]
                    if not n:
                        v.examples = []
            return change

        with_answer = "question 'tuning' is answered with "
        self.cases("values", "values.toml", [
            ("the file is missing, because " + with_answer + "yes", file(False)),
            ("the file is there, but " + with_answer + "no", no(False)),
            ("the file is there, but " + with_answer + "no", no("The values are fixed.")),
            ("the file is a link", link),
            ("the file is not readable as UTF-8", file(b"schema = 1\n# Gr\xf6\xdfe\n")),
            ("the file has 100001 bytes, limit 100000", sized(100001)),
            ("not valid TOML", file("schema = \n")),
            ("schema is not 1", lambda v: setattr(v, "top", ["schema = 2"])),
            ("schema is not 1", lambda v: setattr(v, "top", [])),
            ("unknown field 'title'", lambda v: v.top.append('title = "x"')),
            ("0 values, one to eight are needed", count("values", 0)),
            ("9 values, one to eight are needed", count("values", 9)),
            ("0 examples, one to eight are needed", count("examples", 0)),
            ("9 examples, one to eight are needed", count("examples", 9))],
            with_parts("tuning"))
        full = Operated()
        sized(100000)(full)
        self.assertEqual(len(full.files["values.toml"].encode()), 100000)
        self.assertAccepted(full)

    def test_fields_of_a_value(self):
        """V12.2: STV-076, format values, message specs.values about one value."""
        def edit(i, **fields):
            return lambda v: v.values[i].update(fields)

        def drop(i, field):
            return lambda v: v.values[i].pop(field) is None and None

        wrong = "value {}: field '{}' has the wrong form"
        outside = "value {}: start lies outside its limits"
        self.cases("values", "values.toml", [
            *((f"value 1: field '{f}' is missing", drop(0, f))
              for f in ("id", "name", "kind", "start", "longest")),
            *((f"value 2: field '{f}' is missing", drop(1, f))
              for f in ("start", "least", "most", "step")),
            ("value 1: unknown field 'colour'", edit(0, colour="red")),
            *((wrong.format(1, f), edit(0, **{f: x})) for f, x in (
                ("id", "Undo"), ("id", "a" * 41), ("name", "n" * 61), ("name", "a\nb"),
                ("name", 5), ("kind", "colour"), ("start", 5), ("hint", "h" * 121),
                ("hint", "a\nb"), ("longest", 0), ("longest", 301), ("longest", "60"))),
            *((wrong.format(2, f), edit(1, **{f: x})) for f, x in (
                ("start", "6"), ("start", True), ("least", "2"), ("most", "15"), ("step", 0),
                ("step", -1), ("unit", "u" * 21), ("unit", "a\nb"))),
            ("value 2: field '(least|most)' has the wrong form", edit(1, least=6, most=6)),
            ("value 2: id 'undo-text' is there twice", edit(1, id="undo-text")),
            (outside.format(1), edit(0, longest=5)),
            *((outside.format(2), edit(1, start=x)) for x in (1, 16, 6.5)),
            (outside.format(2), edit(1, step=3))], with_parts("tuning"))

    def test_examples(self):
        """V12.2: STV-076, format values, message specs.values about one example."""
        def edit(**fields):
            return lambda v: v.examples[0].update(fields)

        def drop(field):
            return lambda v: v.examples[0].pop(field) is None and None

        own = "example 1: "
        self.cases("values", "values.toml", [
            ("value 'undo-time' occurs in no example", lambda v: v.examples.pop() and None),
            (own + "field 'name' is missing", drop("name")),
            (own + "field 'text' is missing", drop("text")),
            (own + "unknown field 'note'", edit(note="x")),
            (own + "field 'name' has the wrong form", edit(name="n" * 61)),
            (own + "field 'text' has the wrong form", edit(text="{undo-text}".ljust(301))),
            (own + "field 'fill' has the wrong form", edit(fill="x")),
            (own + r"'\{nobody\}' is unknown", edit(text="{undo-text} {nobody}")),
            (own + "word 'undo-time' is the id of a value", edit(fill={"undo-time": "7"}))],
            with_parts("tuning"))

    def test_unanswered_optional_questions(self):
        """V12.3: STV-024, STV-054, STV-067. No finding, no part, and a file without effect."""
        version = quiet()
        version.files["values.toml"] = "schema = 7 # <b>neither</b> valid\n[[value]\n"
        self.assertAccepted(version)
        page = self.page("notes@v1")
        self.assertFalse(set(OPERATED.values()) & set(page.ids))
        self.assertEqual(page.root.all("script"), [])
        text = page["contract"].text()
        self.assertIn(UNUSED, text)
        self.assertOrder(text, "Catalog of notes", "schema = 7 # <b>neither</b> valid",
                         "Background of notes.")
        fold = page["contract"].deepest("schema = 7").inside("details")
        self.assertIsNotNone(fold)
        answers = {row[0]: row[1].lower() for row in rows(page["selection"], SELECTION)}
        self.assertEqual(answers["Can something be switched on and off?"], "not answered")
        self.assertEqual(list(answers.values()).count("not answered"), 4)

    def test_answer_no_to_an_optional_question(self):
        """V12.3: STV-054. A no needs no reason and is not `not answered`."""
        version = quiet()
        version.answers.update(interaction=False, flags="Nothing to switch.", tuning=False)
        self.assertAccepted(version)
        found = {row[0]: row[1] for row in rows(self.page("notes@v1")["selection"], SELECTION)}
        self.assertEqual(found["Can something be switched on and off?"], "No Nothing to switch.")
        self.assertEqual(found["Are you to choose a text or a number yourself?"], "No")
        self.assertEqual(found["Are there five or more tasks to put in order?"].lower(),
                         "not answered")

    def test_answers_of_another_type(self):
        """V12.3: STV-054, message specs.answers for an optional question."""
        self.cases("answers", "SPEC.toml", [
            ("'flags' is not true, false, or a reason", lambda v: v.answers.update(flags=1)),
            ("unknown question 'switches'", lambda v: v.answers.update(switches=True))],
            with_parts())

    def test_rulebook_of_version_2(self):
        """V12.4: STV-053. A bundle with 15 questions works as before."""
        self.rulebook_without(*OPTIONAL)
        version = quiet()
        self.assertAccepted(version)
        page = self.page("notes@v1")
        self.assertEqual(len(rows(page["selection"], SELECTION)), 15)
        self.assertEqual(page.root.all("script"), [])
        version.answers["flags"] = True
        self.put(version)
        self.finding(self.check(), "answers", version, "SPEC.toml", "unknown question 'flags'")

    def test_rulebook_without_one_part(self):
        """V12.4: STV-053. The parts that the bundle has stay, the other one is unknown."""
        self.rulebook_without("tuning")
        version = Operated(parts=("flags", "backlog"))
        place = version.write(self.repo)
        self.assertAccepted(version)
        page = self.page("notes@v1")
        self.assertEqual(choices(page), [*head_lines(version, place), *SWITCH_LINES,
                                         *TASK_LINES, KEEP])
        self.assertEqual(len(rows(page["selection"], SELECTION)), 18)
        version.answers["tuning"] = True
        self.put(version)
        self.finding(self.check(), "answers", version, "SPEC.toml", "unknown question 'tuning'")


if __name__ == "__main__":
    unittest.main()
