# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Acceptance tests of the records and of the command adherence (feature
specification standards-adherence@v1, journeys H1 to H3; journey A19 of
standards-architecture@v18), in temporary repositories."""
import atexit, datetime, functools, re, shutil, subprocess, sys, tempfile, tomllib, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import REPO, commit_all, copy_repo, git, init_repo, run, tree_hash

SPEC = REPO / "docs/specs/standards-adherence/v1/interfaces.toml"
SETTINGS = 'schema = 1\n\n[repository]\nprofiles = ["cli"]\n{}\n[approval]\nmode = "owner"\n'
PLAIN = SETTINGS.format("")
ON, OFF = "\n[adherence]\nrecord = true\n", "\n[adherence]\nrecord = false\n"
TEXT = "Please add lines, as `{prefix}agent-use.md` says: `Skill: <name>` for each skill."
REQUEST = "schema = 1\ntext = {}\n"
LAST = ("{} no records. A skill or rule that is not listed may still have been used "
        "or broken.")
NO_COMMIT = "error: adherence: {} names no commit here; fix: fetch it or correct the name\n"
SKILL_HEAD, RULE_HEAD = "skill used missed why missed", "rule check review later"
CHECK_HEAD, EXCEPTION_HEAD = "check skipped", "exception until"
MODES = ("source", "consumer")
TOOL = {"source": "scripts/standards.py", "consumer": ".standards/standards.py"}


@functools.cache
def base():
    """A folder with `source`, a copy of this repository whose bundle holds the
    request TEXT, and `consumer`, a repository with this bundle installed."""
    tmp = tempfile.TemporaryDirectory()
    atexit.register(tmp.cleanup)
    root = Path(tmp.name)
    copy_repo(root / "source", with_git=False)
    (root / "source/standards/adherence.toml").write_text(REQUEST.format(f"'{TEXT}'"))
    init_repo(root / "source")
    commit_all(root / "source", "base")
    install(root / "source", root / "consumer", PLAIN)
    return root


def install(source, target, settings):
    init_repo(target)
    (target / "standards.toml").write_text(settings)
    r = run(source / TOOL["source"], "install", str(target), "--allow-unreleased", cwd=source)
    if r.returncode:
        raise RuntimeError(r.stdout + r.stderr)


def bundle_skills():
    return sorted(p.name for p in (base() / "source/.agents/skills").glob("s-*"))


def message(*lines, title="feat: something (#1)"):
    """A commit message; the first of `lines` is line 3 of it."""
    return "\n".join((title, "", *lines)) + "\n"


def history(repo, messages, branch="main", parents=()):
    """One commit for each message, oldest first, bytes unchanged; their IDs."""
    out = []
    for i, text in enumerate(messages):
        raw = text if isinstance(text, bytes) else text.encode()
        out.append(f"commit refs/heads/{branch}\ncommitter t <t@example.invalid> "
                   f"{1_780_000_000 + i} +0000\ndata {len(raw)}\n".encode() + raw + b"\n")
        if i == 0:
            out += [f"{'merge' if n else 'from'} {p}\n".encode()
                    for n, p in enumerate(parents)]
    subprocess.run(["git", "-C", str(repo), "fast-import", "--quiet"], check=True,
                   input=b"".join(out), capture_output=True)
    return git(repo, "rev-list", "--first-parent", "--reverse", f"-{len(messages)}",
               branch).stdout.split()


def exceptions(*entries):
    return SETTINGS.format("".join(
        f'\n[[repository.exceptions]]\nrule = "{rule}"\nreason = "SECRET-WHY"\n'
        f'approved_by = "SECRET-WHO"\nexpires = "{day}"\n' for rule, day in entries))


def on_one_day(action, now=datetime.date.today):
    """action(today), again if midnight passed while it ran."""
    while True:
        today = now()
        result = action(today)
        if now() == today:
            return result


def days(number):
    return datetime.timedelta(days=number)


def normal(text):
    """The lines of a report, with one space for each padding; indentation stays."""
    return [line[:len(line) - len(line.lstrip())] + " ".join(line.split())
            for line in text.split("\n")]


def rows(report, head):
    """The lines of the table with this heading, or None if it is not there."""
    lines = normal(report)
    if head not in lines:
        return None
    start = lines.index(head) + 1
    found = []
    for line in lines[start:]:
        if not line or line.endswith("in no change:"):
            break
        found.append(line)
    return found


def every_file(root):
    """{path: bytes} of a folder, .git included."""
    return {p.relative_to(root).as_posix(): p.read_bytes()
            for p in root.rglob("*") if p.is_file()}


class AdherenceCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def equip(self, repo, mode="source", settings=PLAIN):
        """Put tool and bundle into a repository, unseen by its history."""
        repo.mkdir(parents=True, exist_ok=True)
        if (repo / ".git").is_dir():
            (repo / ".git/info").mkdir(exist_ok=True)
            (repo / ".git/info/exclude").write_text("*\n")
        if mode == "source":
            (repo / "scripts").mkdir()
            shutil.copy2(base() / "source" / TOOL[mode], repo / TOOL[mode])
            shutil.copytree(base() / "source/standards", repo / "standards")
        else:
            shutil.copytree(base() / "consumer/.standards", repo / ".standards")
        if settings is not None:
            (repo / "standards.toml").write_text(settings)
        return repo

    def repo(self, *messages, mode="source", settings=PLAIN, name="repo"):
        init_repo(self.tmp / name)
        repo = self.equip(self.tmp / name, mode, settings)
        self.ids = history(repo, messages) if messages else []
        return repo

    def call(self, repo, *args, command="adherence", env=None):
        mode = "source" if (repo / "scripts").is_dir() else "consumer"
        return run(repo / TOOL[mode], command, *args, cwd=repo, env=env)

    def report(self, repo, *args, env=None):
        r = self.call(repo, *args, env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(r.stdout.startswith("adherence: "), r.stdout)
        return r.stdout

    def of(self, *messages, **kw):
        """The report of a new repository with these changes."""
        return self.report(self.repo(*messages, name=tempfile.mkdtemp(dir=self.tmp), **kw))

    def same_lines(self, report, *expected):
        self.assertEqual(normal(report), [*expected, ""], report)


# ---------- H1 Switch recording on ----------

def block(repo):
    """The paragraphs of the generated block of AGENTS.md."""
    text = (repo / "AGENTS.md").read_text()
    inner = re.search(r"<!-- BEGIN COMPANY_STANDARDS[^\n]*-->\n(.*)<!-- END COMPANY_STANDARDS",
                      text, re.S)[1]
    return [" ".join(p.split()) for p in re.split(r"\n\s*\n", inner) if p.strip()]


def generated(repo, *leave_out):
    """Every file but the settings and the request itself."""
    return {k: v for k, v in tree_hash(repo).items()
            if k not in ("standards.toml", "standards/adherence.toml", *leave_out)}


class SourceRecordingTest(AdherenceCase):
    """H1 in the repository that holds the bundle."""

    def setUp(self):
        super().setUp()
        self.root = self.tmp / "source"
        shutil.copytree(base() / "source", self.root, symlinks=True)
        self.settings = (self.root / "standards.toml").read_text()
        # The repository may record for itself: start without the table.
        self.settings = re.sub(r"(?ms)^\[adherence\]\n.*?(?=^\[|\Z)", "", self.settings)
        self.request = self.root / "standards/adherence.toml"
        self.sync()
        self.before = generated(self.root)

    def sync(self, extra="", *args, code=0):
        (self.root / "standards.toml").write_text(self.settings + extra)
        r = self.call(self.root, *args, command="sync")
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout

    def test_switched_off(self):
        """STH-001, STH-002, STA-081: off is the same as no table, byte by byte."""
        for extra in (OFF, "\n[adherence]\n"):
            with self.subTest(extra):
                self.sync(extra)
                self.assertEqual(generated(self.root), self.before)
        self.request.unlink()
        self.sync()
        self.assertEqual(generated(self.root), self.before)

    def test_switched_on_and_off_again(self):
        """STH-002, STA-081: one more paragraph, the last one; no skill changes."""
        before = block(self.root)
        self.sync(ON)
        self.assertEqual(block(self.root), [*before, TEXT.replace("{prefix}", "standards/")])
        self.assertEqual(generated(self.root, "AGENTS.md"),
                         {k: v for k, v in self.before.items() if k != "AGENTS.md"})
        once = tree_hash(self.root)
        self.sync(ON)
        self.assertEqual(tree_hash(self.root), once)
        self.sync(ON, "--check")
        self.sync()
        self.assertEqual(generated(self.root), self.before)

    def test_setting_makes_the_block_stale(self):
        """STH-002: a check notices that the paragraph is missing."""
        self.assertIn("stale: AGENTS.md; fix: run sync", self.sync(ON, "--check", code=1))

    def test_bundle_without_request(self):
        """STH-002: nothing changes, and it is no finding."""
        self.request.unlink()
        self.sync(ON)
        self.assertEqual(generated(self.root), self.before)
        self.sync(ON, "--check")

    def test_broken_request(self):
        """STH-002: lint.adherence, whether recording is on or off."""
        words = " ".join(["word"] * 61)
        cases = {
            "no TOML": "text = \n", "no schema": 'text = "Hello."\n',
            "other schema": 'schema = 2\ntext = "Hello."\n', "no text": "schema = 1\n",
            "a number": REQUEST.format("7"), "empty": REQUEST.format('""'),
            "two lines": REQUEST.format(r'"One.\nTwo."'),
            "61 words": REQUEST.format(f'"{words}"'),
            "control character": REQUEST.format(r'"One.\u0007"'),
            "start of a comment": REQUEST.format('"One <!-- two."'),
            "end of a comment": REQUEST.format('"One --> two."')}
        for name, text in cases.items():
            for extra in ("", ON) if name in ("no TOML", "two lines") else ("",):
                with self.subTest(name, recording=bool(extra)):
                    self.request.write_text(text)
                    self.assertRegex(self.sync(extra, code=1),
                                     r"(?m)^error: standards/adherence\.toml: .+; fix: .+$")

    def test_longest_request(self):
        """STH-002, STA-081: 60 words are allowed."""
        self.request.write_text(REQUEST.format('"' + " ".join(["word"] * 60) + '"'))
        self.sync(ON)
        self.assertEqual(block(self.root)[-1].split(), ["word"] * 60)


class ConsumerRecordingTest(AdherenceCase):
    """H1 in a repository that uses the bundle."""

    def setUp(self):
        super().setUp()
        self.root = self.tmp / "consumer"
        shutil.copytree(base() / "consumer", self.root, symlinks=True)

    def put(self, settings, command, code=0):
        (self.root / "standards.toml").write_text(settings)
        r = self.call(self.root, command=command)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout

    def test_install_and_sync(self):
        """STH-001, STH-002: both add the text; the check passes for either value."""
        self.assertIn(".standards/adherence.toml", tree_hash(self.root))
        before, paragraphs = generated(self.root), block(self.root)
        self.put(PLAIN + OFF, "sync")
        self.assertEqual(generated(self.root), before)
        self.put(PLAIN + OFF, "check")
        self.put(PLAIN + ON, "sync")
        self.put(PLAIN + ON, "check")
        self.assertEqual(block(self.root),
                         [*paragraphs, TEXT.replace("{prefix}", ".standards/")])
        self.assertEqual(generated(self.root, "AGENTS.md"),
                         {k: v for k, v in before.items() if k != "AGENTS.md"})
        for extra, same in ((ON, generated(self.root)), (OFF, before)):
            install(base() / "source", self.tmp / extra.split()[-1], PLAIN + extra)
            self.assertEqual(generated(self.tmp / extra.split()[-1]), same)

    def test_schema(self):
        """STH-001: only true and false, and only this key."""
        for text, at in (('record = "yes"', "record"), ("record = 1", "record"),
                         ("record = true\ncolour = 1", "colour")):
            with self.subTest(text):
                out = self.put(f"{PLAIN}\n[adherence]\n{text}\n", "check", code=1)
                self.assertRegex(out, rf"(?m)^error: standards\.toml: adherence\.{at}: .+; fix: ")


class RequestOfTheCompanyTest(unittest.TestCase):
    def test_company_text(self):
        """STH-002: the bundle of this repository asks with the agreed words."""
        formats = {f["id"]: f for f in tomllib.loads(SPEC.read_text())["format"]}
        path = REPO / "standards/adherence.toml"
        self.assertTrue(path.is_file(), "standards/adherence.toml is missing")
        self.assertEqual(tomllib.loads(path.read_text()),
                         {"schema": 1, "text": formats["request"]["company_text"]})


class OtherBundleTest(AdherenceCase):
    def test_bundle_of_another_organisation(self):
        """STH-002, STH-009: without a request nothing changes, and the report works."""
        root = self.tmp / "acme"
        r = run(base() / "source/scripts/standards.py", "new-bundle", str(root), "--name",
                "acme-co", "--owner", "Acme Ltd", cwd=base() / "source")
        self.assertEqual(r.returncode, 0, r.stderr)
        (root / "standards/adherence.toml").unlink(missing_ok=True)
        init_repo(root)
        history(root, [message("Skill: s-own")])
        sync = lambda: self.assertEqual(self.call(root, command="sync").returncode, 0)
        sync()
        before = generated(root)
        settings = (root / "standards.toml").read_text()
        (root / "standards.toml").write_text(settings + ON)
        sync()
        self.assertEqual(generated(root), before)
        report = self.report(root)
        self.assertEqual(rows(report, SKILL_HEAD), ["s-own 1 0"])
        self.assertNotIn("s-iso-audit", report)
        own = sorted(p.name for p in (root / ".agents/skills").glob("s-*"))
        self.assertEqual(re.findall(r"s-[a-z-]+", report.split("in no change:")[1]), own)


# ---------- H2 Read the report ----------

class ReportTest(AdherenceCase):
    def test_full_example(self):
        """STH-008, STH-009, STH-010: the numbers of design/report.txt."""
        lines = [[] for _ in range(42)]

        def put(text, *numbers):
            for n in numbers:
                lines[n].append(text)
        put("Skill: s-architecture", *range(14))
        put("Skill: s-architecture missed: description", 14, 15)
        put("Skill: s-architecture missed: overlooked", 16)
        put("Skill: s-language-guides", *range(17, 29))
        put("Skill: s-security", 25, 26)
        put("Skill: s-security missed: description", 27, 28, 29)
        put("Skill: s-security missed: direct", 30)
        put("Finding: LNG-PY-005 check", *range(9))
        put("Finding: SEC-012 review", 9, 10, 11)
        put("Finding: SEC-012 later", 12)
        put("Check: compatibility skipped by Dana: urgent", 3, 41)
        old = [message("Skill: s-pause", "Finding: ABL-001 check", "Skill: ???")] * 2
        repo = self.repo(*old, *(message(*entry) for entry in lines))
        git(repo, "tag", "-a", "v1.4.0", "-m", "release", self.ids[1])

        def dated(today):
            (repo / "standards.toml").write_text(exceptions(
                ("VER-066", today + days(63)), ("UID-012", today - days(27))))
            return today, self.report(repo, "--since", "v1.4.0")
        today, report = on_one_day(dated)
        unused = [s for s in bundle_skills()
                  if s not in ("s-architecture", "s-language-guides", "s-security")]
        names = ["  " + ", ".join(unused[i:i + 5]) for i in range(0, len(unused), 5)]
        self.same_lines(
            report,
            "adherence: 42 changes since v1.4.0, 31 with records", "",
            SKILL_HEAD,
            "s-architecture 14 3 description 2, overlooked 1",
            "s-language-guides 12 0",
            "s-security 2 4 description 3, direct 1",
            f"{len(unused)} skills are named in no change:",
            *(line + "," for line in names[:-1]), names[-1], "",
            RULE_HEAD, "SEC-012 0 3 1", "LNG-PY-005 9 0 0", "",
            CHECK_HEAD, "compatibility 2", "",
            EXCEPTION_HEAD, f"UID-012 {today - days(27)}, expired",
            f"VER-066 {today + days(63)}, 63 days left", "",
            LAST.format("11 changes have"))
        self.aligned(report)

    def aligned(self, report):
        """Numbers end below the end of their heading; texts start below its start."""
        for part in report.rstrip("\n").split("\n\n")[1:-1]:
            head, *body = part.split("\n")
            for line in body:
                if line.endswith("in no change:"):
                    break
                cells = list(re.finditer(r"\S+", line))
                for word in re.finditer(r"used|(?<!why )missed|check\b|review|later|skipped",
                                        head):
                    if word.start():
                        self.assertIn(word.end(), [c.end() for c in cells], report)
                for word in re.finditer(r"why missed|until", head):
                    if len(line) > word.start():
                        self.assertIn(word.start(), [c.start() for c in cells], report)

    def test_message_of_the_design(self):
        """STH-009, H2 step 1: the lines of design/message.txt."""
        text = (SPEC.parent / "design/message.txt").read_text()
        report = self.of(text)
        self.assertEqual(rows(report, SKILL_HEAD),
                         ["s-architecture 1 0", "s-security 0 1 description 1"])
        self.assertEqual(rows(report, RULE_HEAD), ["SEC-012 0 1 0", "LNG-PY-005 1 0 0"])

    def test_counted_once_in_one_change(self):
        """STH-010: the same skill, rule and place, or check; used wins over missed."""
        one = message("Skill: s-learn", "Skill: s-learn", "Finding: SEC-012 review",
                      "Finding: SEC-012 review", "Finding: SEC-012 later",
                      "Finding: SEC-012 check", "Check: docs skipped by A: b",
                      "Check: docs skipped by C: d", "Skill: s-pause missed: direct",
                      "Skill: s-pause", "Skill: s-resume", "Skill: s-resume missed: direct",
                      "Skill: s-roadmap missed: direct", "Skill: s-roadmap missed: direct")
        report = self.of(one)
        self.assertEqual(rows(report, SKILL_HEAD),
                         ["s-learn 1 0", "s-pause 1 0", "s-resume 1 0",
                          "s-roadmap 0 1 direct 1"])
        self.assertEqual(rows(report, RULE_HEAD), ["SEC-012 1 1 1"])
        self.assertEqual(rows(report, CHECK_HEAD), ["docs 1"])
        report = self.of(one, one)
        self.assertEqual(rows(report, SKILL_HEAD)[0], "s-learn 2 0")
        self.assertEqual(rows(report, RULE_HEAD), ["SEC-012 2 2 2"])
        self.assertEqual(rows(report, CHECK_HEAD), ["docs 2"])

    def test_first_cause_applies(self):
        """STH-010: with several causes, the first one in the order of `cause`."""
        causes = ["not-offered", "left-out", "direct", "description", "overlooked"]
        wanted = message(*(f"Skill: s-{first} missed: {cause}"
                           for i, first in enumerate(causes[:-1])
                           for cause in reversed(causes[i:])))
        self.assertEqual(rows(self.of(wanted), SKILL_HEAD),
                         sorted(f"s-{c} 0 1 {c} 1" for c in causes[:-1]))

    def test_order(self):
        """STH-010: the order of skills, causes, rules, checks, and unused skills."""
        report = self.of(
            message("Skill: s-b", "Skill: s-z missed: overlooked", "Finding: SEC-003 check",
                    "Finding: SEC-002 check", "Finding: SEC-004 later",
                    "Finding: SEC-001 check", "Check: zeta skipped by A: b"),
            message("Skill: s-z missed: description", "Finding: SEC-003 check",
                    "Finding: SEC-005 review", "Finding: SEC-005 check"),
            message("Skill: s-z missed: direct", "Finding: SEC-006 review",
                    "Check: zeta skipped by A: b"),
            message("Skill: s-z missed: left-out", "Finding: SEC-006 later"),
            message("Skill: s-z missed: not-offered", "Check: alpha skipped by A: b"),
            message("Skill: s-z missed: overlooked"),
            message("Skill: s-a missed: direct"), message("Skill: s-c"), message("Skill: s-c"))
        self.assertEqual(rows(report, SKILL_HEAD), [
            "s-z 0 6 overlooked 2, not-offered 1, left-out 1, direct 1, description 1",
            "s-c 2 0", "s-a 0 1 direct 1", "s-b 1 0"])
        self.assertEqual(rows(report, RULE_HEAD), [
            "SEC-006 0 1 1", "SEC-005 1 1 0", "SEC-004 0 0 1", "SEC-003 2 0 0",
            "SEC-001 1 0 0", "SEC-002 1 0 0"])
        self.assertEqual(rows(report, CHECK_HEAD), ["alpha 1", "zeta 2"])
        self.assertIn(f"\n{len(bundle_skills())} skills are named in no change:\n", report)

    def test_unknown_names_are_listed(self):
        """STH-010: skills, rules, and checks that the bundle does not know."""
        report = self.of(message("Skill: my-own-2", "Finding: ZZZZ-YYYY-999 later",
                                 "Check: our-own-3 skipped by A: b"))
        self.assertEqual(rows(report, SKILL_HEAD), ["my-own-2 1 0"])
        self.assertEqual(rows(report, RULE_HEAD), ["ZZZZ-YYYY-999 0 0 1"])
        self.assertEqual(rows(report, CHECK_HEAD), ["our-own-3 1"])

    def test_parts_without_entry(self):
        """STH-009: each part only if it has an entry; the unused skills need a skill."""
        both = LAST.format("0 changes have")
        self.same_lines(self.of(message("Finding: SEC-012 later")),
                        "adherence: 1 change, 1 with records", "",
                        RULE_HEAD, "SEC-012 0 0 1", "", both)
        self.same_lines(self.of(message(*(f"Skill: {s}" for s in bundle_skills()))),
                        "adherence: 1 change, 1 with records", "",
                        SKILL_HEAD, *(f"{s} 1 0" for s in bundle_skills()), "", both)

    def test_no_records(self):
        """STH-009, STH-012: number, exceptions, last line; a skipped check is no record."""
        self.same_lines(self.of(message(), message(), message()),
                        "adherence: 3 changes, 0 with records", "", LAST.format("3 changes have"))
        self.same_lines(self.of(message(), message("Check: docs skipped by A: b")),
                        "adherence: 2 changes, 0 with records", "", CHECK_HEAD, "docs 1", "",
                        LAST.format("2 changes have"))
        self.same_lines(
            self.of(message(), settings=exceptions(("SEC-012", "2001-02-03"))),
            "adherence: 1 change, 0 with records", "", EXCEPTION_HEAD,
            "SEC-012 2001-02-03, expired", "", LAST.format("1 change has"))

    def test_singular(self):
        """The number 1 stands with the singular (output report)."""
        first, *others = bundle_skills()
        report = self.of(message(*(f"Skill: {s}" for s in others)), message("Skill: ?"))
        self.assertIn(f"\n1 skill is named in no change:\n  {first}\n", report)
        self.assertIn(f"\n1 line is not readable: {self.ids[1][:12]} line 3\n", report)
        self.assertTrue(report.endswith("\n" + LAST.format("1 change has") + "\n"), report)

    def test_exceptions(self):
        """STH-009, STH-010: days left, by rule and last day, also for unknown rules."""
        def dated(today):
            wanted = [("ABC-999", today + days(400), "400 days left"),
                      ("SEC-012", today - days(1), "expired"),
                      ("SEC-012", today, "0 days left"),
                      ("SEC-012", today + days(1), "1 day left"),
                      ("SEC-012", today + days(2), "2 days left"),
                      ("VER-066", today - days(500), "expired")]
            report = self.of(message(), settings=exceptions(
                *((rule, day) for rule, day, _ in reversed(wanted))))
            return report, [f"{rule} {day}, {left}" for rule, day, left in wanted]
        report, wanted = on_one_day(dated)
        self.assertEqual(rows(report, EXCEPTION_HEAD), wanted)
        self.assertNotIn("SECRET", report)

    def test_today_is_the_local_date(self):
        """STH-009: two places whose dates always differ."""
        repo = self.repo(message())
        for hours in (14, -12):
            zone = datetime.timezone(datetime.timedelta(hours=hours))

            def dated(today, hours=hours):
                (repo / "standards.toml").write_text(exceptions(("SEC-012", today)))
                return today, self.report(repo, env={"TZ": f"XXX{-hours:+d}"})
            with self.subTest(hours):
                today, report = on_one_day(dated, lambda zone=zone: datetime.datetime.now(zone).date())
                self.assertEqual(rows(report, EXCEPTION_HEAD), [f"SEC-012 {today}, 0 days left"])

    def test_without_settings_file(self):
        """STH-009, H3 step 5: a report without exceptions."""
        for mode in MODES:
            with self.subTest(mode):
                self.same_lines(self.of(message(), settings=None, mode=mode),
                                "adherence: 1 change, 0 with records", "",
                                LAST.format("1 change has"))

    def test_same_in_both_modes_and_nothing_written(self):
        """STH-008, STH-013, STA-082: twice, recording on or off, bytes unchanged."""
        messages = [message("Skill: s-learn", "Finding: SEC-012 review", "Skill: ?",
                            "Check: docs skipped by Dana: urgent"), message()]
        reports = set()
        for mode in MODES:
            repo = self.repo(*messages, mode=mode, name=mode)
            for extra in ("", ON, OFF):
                (repo / "standards.toml").write_text(
                    exceptions(("SEC-012", "2001-02-03")) + extra)
                before = every_file(repo)
                reports |= {self.report(repo), self.report(repo)}
                self.assertEqual(every_file(repo), before)
            self.assertEqual(git(repo, "status", "--porcelain").stdout, "")
        self.assertEqual(len(reports), 1, reports)

    def test_settings_of_git_do_not_matter(self):
        """STH-013: the same history gives the same output, also in another locale."""
        repo = self.repo(message("Skill: s-learn", "Skill: ?"), message("Finding: SEC-012 check"))
        want = self.report(repo)
        for key, value in (("color.ui", "always"), ("log.showSignature", "true"),
                           ("log.decorate", "full"), ("format.pretty", "oneline"),
                           ("i18n.logOutputEncoding", "UTF-16"), ("log.showRoot", "false")):
            git(repo, "config", key, value)
        self.assertEqual(self.report(repo, env={"LC_ALL": "C"}), want)

    def test_help(self):
        """The command stands in the help, in both modes (command adherence)."""
        for mode in MODES:
            with self.subTest(mode):
                r = run(base() / mode / TOOL[mode], "--help", cwd=self.tmp)
                self.assertIn("adherence [--since <ref>]", r.stdout)


class WhichChangesTest(AdherenceCase):
    """STH-008: which commits are changes, and what is missing."""

    def test_first_parent_and_since(self):
        """H2 step 3: a merge counts once; --since leaves out what the ref reaches."""
        repo = self.repo(message("Skill: s-first"), message("Skill: s-second"))
        first, second = self.ids
        side = history(repo, [message("Skill: s-side"), message("Skill: s-side")],
                       "side", [first])[-1]
        merge, last = history(repo, [message("Skill: s-merge"), message("Skill: s-last")],
                              "main", [second, side])
        git(repo, "tag", "v1", second)
        names = lambda *args: [row.split()[0]
                               for row in rows(self.report(repo, *args), SKILL_HEAD) or []]
        self.assertEqual(names(), ["s-first", "s-last", "s-merge", "s-second"])
        for ref, want in (("v1", ["s-last", "s-merge"]), (merge, ["s-last"]),
                          (merge[:12], ["s-last"]),
                          ("side", ["s-last", "s-merge", "s-second"]), ("main", [])):
            with self.subTest(ref):
                self.assertEqual(names("--since", ref), want)
                self.assertTrue(self.report(repo, "--since", ref).startswith(
                    f"adherence: {len(want)} change{'s' * (len(want) != 1)} since {ref}, "
                    f"{len(want)} with records\n"))

    def test_limit(self):
        """H3 step 6: the newest 5,000, and the report says that there are more."""
        note = "older changes were left out: only the newest 5,000 are read"
        repo = self.repo(message("Skill: s-oldest"), message("Skill: s-second"),
                         *[message()] * 4998, message("Skill: s-newest"))
        number = r"\Aadherence: 5,?000 changes{}, {} with records\n"
        report = self.report(repo)
        self.assertRegex(report, number.format("", 2))
        self.assertEqual(rows(report, SKILL_HEAD), ["s-newest 1 0", "s-second 1 0"])
        self.assertLess(-1, normal(report).index(note))
        self.assertLess(normal(report).index(note), normal(report).index(SKILL_HEAD))
        report = self.report(repo, "--since", self.ids[0])
        self.assertRegex(report, number.format(f" since {self.ids[0]}", 2))
        self.assertNotIn("left out", report)
        git(repo, "update-ref", "HEAD", self.ids[-2])
        report = self.report(repo)
        self.assertRegex(report, number.format("", 2))
        self.assertNotIn("left out", report)

    def test_shallow_clone(self):
        """H3 step 6: the report says that older changes are missing."""
        note = "this clone is shallow: older changes are missing"
        origin = self.repo(*[message("Skill: s-learn")] * 4, name="origin")
        for name, depth, number in (("shallow", ["--depth", "2"], 2), ("full", [], 4)):
            with self.subTest(name):
                git(self.tmp, "clone", "-q", *depth, origin.as_uri(), name)
                lines = normal(self.report(self.equip(self.tmp / name, "consumer")))
                self.assertEqual(lines[0], f"adherence: {number} changes, {number} with records")
                self.assertEqual(note in lines[:lines.index(SKILL_HEAD)], bool(depth))
                self.assertIn(f"s-learn {number} 0", lines)

    def test_partial_clone_fetches_nothing(self):
        """STH-013, STA-082, A19 step 3: also not for a ref that is not here."""
        origin = self.tmp / "origin"
        init_repo(origin)
        (origin / "file.txt").write_text("content\n")
        commit_all(origin, message("Skill: s-learn"))
        git(origin, "config", "uploadpack.allowFilter", "true")
        git(origin, "config", "uploadpack.allowAnySHA1InWant", "true")
        blob = git(origin, "rev-parse", "HEAD:file.txt").stdout.strip()
        git(self.tmp, "clone", "-q", "--no-checkout", "--filter=tree:0", origin.as_uri(),
            "clone")
        repo = self.equip(self.tmp / "clone", "consumer")
        called, trap = self.tmp / "called", self.tmp / "upload-pack"
        trap.write_text(f'#!/bin/sh\n: > "{called}"\nexec git-upload-pack "$@"\n')
        trap.chmod(0o755)
        git(repo, "config", "remote.origin.uploadpack", str(trap))
        before = every_file(repo)
        self.assertEqual(rows(self.report(repo), SKILL_HEAD), ["s-learn 1 0"])
        r = self.call(repo, "--since", blob)
        self.assertEqual((r.returncode, r.stdout), (1, NO_COMMIT.format(blob)))
        self.assertFalse(called.exists(), "something was fetched")
        self.assertEqual(every_file(repo), before)
        git(repo, "fetch", "-q", "origin", blob)
        self.assertTrue(called.exists(), "the trap of this test does not work")


# ---------- H3 Odd lines and misuse ----------

class LinesTest(AdherenceCase):
    def test_five_unreadable_lines(self):
        """H3 step 1: number and the first three places, newest change first."""
        report = self.of(
            message("Skill: s-security missed: no idea", "Skill: s-learn"),
            message("Finding: SEC-12 review", "Skill:  s-security"),
            message(), message("text", "Finding: SEC-012 later on", "Skill: s-pause and more"))
        old, middle, _, new = (i[:12] for i in self.ids)
        line = next(l for l in report.split("\n") if "not readable" in l)
        # Whether `...` ends the list of more than three places is open.
        self.assertRegex(line, rf"^5 lines are not readable: {new} line 4, {new} line 5, "
                               rf"{middle} line 3(, \.\.\.)?$")
        self.assertNotIn(old, report)
        for text in ("no idea", "SEC-12", "later on", "and more", "s-pause and"):
            self.assertNotIn(text, report)
        self.assertEqual(rows(report, SKILL_HEAD), ["s-learn 1 0"])
        self.assertIsNone(rows(report, RULE_HEAD))
        self.assertTrue(report.startswith("adherence: 4 changes, 1 with records\n"), report)

    def test_unreadable(self):
        """STH-011, STH-015: each breaks the format; none is counted or printed."""
        lines = [
            "Skill: ", "Skill: s-Xq", "Skill: xq_1", "Skill: xq ", "Skill: xq\t", "Skill: \txq",
            "Skill: " + "x" * 65, "Skill: xqé", "Skill: xq missed", "Skill: xq missed: ",
            "Skill: xq missed:direct", "Skill: xq missed:  direct", "Skill: xq  missed: direct",
            "Skill: xq missed: Direct", "Skill: xq missed: direct, overlooked",
            "Skill: xq missed: direct ", "Skill: xq, xr", "Skill: xq\x1b[31m", "Skill: xq\x07",
            "Skill: " + "x" * 10_000, "Skill: xq\u2028Skill: xr", "Skill: xq\x85Skill: xr",
            "Skill: xq\rSkill: xr", "Skill: xq\x0cSkill: xr", "Skill: xq\u200b",
            "Finding: ", "Finding: SEC-012", "Finding: SEC-012 ", "Finding: SEC-012 Review",
            "Finding: SEC-012 merge", "Finding: SEC-012  review", "Finding: SEC-012 review ",
            "Finding:  SEC-012 review", "Finding: SEC-0123 review", "Finding: S-012 review",
            "Finding: ABCDE-012 review", "Finding: AB-ABCDE-012 review",
            "Finding: sec-012 review", "Finding: SEC-٠١٢ review",
            "Finding: SEC-012 review: text", "Finding: review SEC-012"]
        # A valid record between them shows that the rest of the message still counts.
        repo = self.repo(*(message(line, "Skill: s-learn") for line in lines),
                         b"title\n\nSkill: xq\xff\nSkill: s-learn\n")
        r = self.call(repo)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        number = len(lines) + 1
        places = ", ".join(f"{i[:12]} line 3" for i in self.ids[:-4:-1])
        self.assertRegex(r.stdout, rf"\n{number} lines are not readable: {places}(, \.\.\.)?\n")
        self.assertEqual(rows(r.stdout, SKILL_HEAD), [f"s-learn {number} 0"])
        self.assertIsNone(rows(r.stdout, RULE_HEAD))
        self.assertNotRegex(r.stdout + r.stderr, r"xq|xr|xxx|[\x00-\x09\x0b-\x1f\x7f-\x9f]")
        for line in lines:   # each on its own, so that two errors cannot hide each other
            if line in ("Skill: xq\u2028Skill: xr", "Skill: xq\rSkill: xr",
                        "Skill: " + "x" * 65, "Finding: SEC-٠١٢ review"):
                with self.subTest(line):
                    self.assertIn("\n1 line is not readable: ", self.of(message(line)))

    def test_readable(self):
        """STH-010, STH-011: the limits of the format, and a carriage return at the end."""
        long = "x" * 64
        report = self.of(message(
            f"Skill: {long}", "Skill: a", "Skill: s-learn\r", "Skill: s-pause missed: direct\r",
            "Finding: AB-A-000 check\r", "Finding: ABCD-ABCD-999 review", "Finding: ABCD-001 later",
            "Check: docs skipped by A: b\r"))
        self.assertEqual(rows(report, SKILL_HEAD),
                         ["a 1 0", "s-learn 1 0", "s-pause 0 1 direct 1", f"{long} 1 0"])
        self.assertEqual(rows(report, RULE_HEAD),
                         ["ABCD-001 0 0 1", "ABCD-ABCD-999 0 1 0", "AB-A-000 1 0 0"])
        self.assertEqual(rows(report, CHECK_HEAD), ["docs 1"])
        self.assertNotIn("not readable", report)

    def test_records_anywhere_in_the_message(self):
        """STH-011: line 1 is the title; the last line needs no line feed."""
        report = self.of("Skill: s-learn", "Skill: ?\n\nSkill: s-learn\n\nmore\nSkill: s-pause")
        self.assertEqual(rows(report, SKILL_HEAD), ["s-learn 2 0", "s-pause 1 0"])
        self.assertIn(f"\n1 line is not readable: {self.ids[1][:12]} line 1\n", report)

    def test_same_unreadable_line_twice(self):
        """STH-011: lines are counted, not texts."""
        report = self.of(message("Skill: ?", "Skill: ?"))
        commit = self.ids[0][:12]
        self.assertIn(f"\n2 lines are not readable: {commit} line 3, {commit} line 4\n", report)

    def test_other_lines(self):
        """STH-011: what begins otherwise is neither a record nor reported."""
        self.same_lines(
            self.of(message("Skill:s-learn", " Skill: s-learn", "skill: s-learn", "Skill",
                            "- Skill: s-learn", "Skills: s-learn", "Finding:", "finding: x",
                            "A Finding: SEC-012 review", "See\u2028Skill: s-learn",
                            "See\rSkill: s-learn", "Check: tests passed 12",
                            "Check: ??", "Checks: nonsense")),
            "adherence: 1 change, 0 with records", "", LAST.format("1 change has"))

    def test_only_in_the_range(self):
        """STH-008, STH-011: --since holds for unreadable lines and checks, too."""
        repo = self.repo(message("Skill: ?", "Check: docs skipped by A: b"), message())
        self.same_lines(self.report(repo, "--since", self.ids[0]),
                        f"adherence: 1 change since {self.ids[0]}, 0 with records", "",
                        LAST.format("1 change has"))

    def test_skipped_checks(self):
        """STH-009, STH-011, STH-015: the check only, whatever the rest of the proof says."""
        good = ["Check: docs skipped by Dana: urgent", "Check: docs passed 5",
                "Check: name-200 skipped by " + "N" * 200 + ": urgent",
                "Check: reason-200 skipped by Dana Müller: " + "ü" * 200,
                "Check: colon skipped by Dana: urgent: very",
                "Check: " + "c" * 64 + " skipped by Dana: urgent"]
        bad = ["Check: bad1 skipped by Dana", "Check: bad2 skipped by Dana: ",
               "Check: bad3 skipped by : urgent", "Check: bad4 skipped by Dana:urgent",
               "Check: bad5  skipped by Dana: urgent", "Check: bad6 skipped by Da:na: urgent",
               "Check: bad7 skipped by " + "N" * 201 + ": urgent",
               "Check: bad8 skipped by Dana: " + "r" * 201,
               "Check: bad9 skipped by Dana: urgent ", "Check: bad10 skipped by Dana:  urgent",
               "Check: bad11 skipped by  Dana: urgent", "Check: bad12 skipped by Dana: ur\x07gent",
               "Check: bad13 skipped by Dana: ur\u2028gent", "Check: Bad14 skipped by Dana: urgent",
               "Check: " + "d" * 65 + " skipped by Dana: urgent", "Check: bad15 skipped: urgent"]
        r = self.call(self.repo(message(*good, *bad)))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(rows(r.stdout, CHECK_HEAD),
                         ["c" * 64 + " 1", "colon 1", "docs 1", "name-200 1", "reason-200 1"])
        self.assertNotIn("not readable", r.stdout)
        self.assertNotRegex(r.stdout + r.stderr, "Dana|Müller|urgent|very|NN|ü|[Bb]ad|rr")


class MisuseTest(AdherenceCase):
    def no_report(self, r, code):
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        self.assertNotRegex(r.stdout, r"(?m)^adherence: |no records\.")

    def test_no_commit(self):
        """STH-012, H3 step 4: unknown ref, no commit, no git, a ref to something else."""
        for mode in MODES:
            repo = self.repo(message(), mode=mode, name=mode)
            tree = git(repo, "rev-parse", "HEAD^{tree}").stdout.strip()
            for ref in ("v9.9.9", "0" * 40, tree):
                with self.subTest(mode, ref=ref):
                    r = self.call(repo, "--since", ref)
                    self.no_report(r, 1)
                    self.assertEqual(r.stdout, NO_COMMIT.format(ref))
        bare = self.equip(self.tmp / "folder")
        for repo in (self.repo(name="empty"), bare):
            with self.subTest(repo.name):
                r = self.call(repo, env={"GIT_CEILING_DIRECTORIES": str(self.tmp)})
                self.no_report(r, 1)
                self.assertEqual(r.stdout, NO_COMMIT.format("HEAD"))

    def test_usage(self):
        """STH-012, H3 step 4: exit 2."""
        repo = self.repo(message())
        for args in (["--since"], ["--since", "HEAD", "--since", "HEAD"], ["--sinse", "HEAD"],
                     ["--json"], ["--since", "HEAD", "--all"]):
            with self.subTest(args):
                r = self.call(repo, *args)
                self.no_report(r, 2)
                self.assertNotIn("unknown command", r.stderr)

    def test_control_characters_in_a_ref(self):
        """STH-015, H3 step 2: one line, escaped; also where the ref names a commit."""
        repo = self.repo(message("odd\x07text"), message())
        r = self.call(repo, "--since", "v1\x1b[31m\nerror: x\r\x85")
        self.no_report(r, 1)
        self.assertRegex(r.stdout, r"\Aerror: adherence: v1\\x1b\[31m\\.+ names no commit here; "
                                   r"fix: fetch it or correct the name\n\Z")
        self.assertNotRegex(r.stdout + r.stderr, r"[\x00-\x09\x0b-\x1f\x7f-\x9f]")
        r = self.call(repo, "--since", "HEAD^{/odd\x07text}")
        self.assertIn(r"\x07", r.stdout)
        self.assertNotIn("\x07", r.stdout + r.stderr)

    def test_ref_is_no_option_of_git(self):
        """Security section, STA-053: the ref goes to git after --end-of-options."""
        repo, target = self.repo(message()), self.tmp / "written"
        for ref in (f"--output={target}", "--all"):
            with self.subTest(ref):
                r = self.call(repo, "--since", ref)
                self.assertIn(r.returncode, (1, 2), r.stdout + r.stderr)
                self.assertNotIn("unknown command", r.stderr)
                self.assertFalse(target.exists())

    def test_broken_settings(self):
        """STH-012, H3 step 5: the errors of standards.toml, no report."""
        repo = self.repo(message("Skill: s-learn"))
        for name, text in (("no TOML", b"schema = \n"), ("no UTF-8", b'schema = "\xff"\n'),
                           ("other schema", PLAIN.replace("= 1", "= 2").encode()),
                           ("record", (PLAIN + '\n[adherence]\nrecord = "yes"\n').encode())):
            with self.subTest(name):
                (repo / "standards.toml").write_bytes(text)
                r = self.call(repo)
                self.no_report(r, 1)
                self.assertRegex(r.stdout + r.stderr, r"(?m)^error: .*standards\.toml: .+; fix: ")
                self.assertNotIn("Traceback", r.stderr)

    def test_no_verdict(self):
        """STH-012, STA-082: exit 0 whatever the numbers are."""
        for lines in (["Finding: SEC-012 later"] * 3, ["Skill: s-learn missed: overlooked"],
                      ["Skill: ?"] * 50, ["Check: security skipped by A: b"]):
            with self.subTest(lines[0]):
                self.of(message(*lines), settings=exceptions(("SEC-012", "2001-02-03")))


if __name__ == "__main__":
    unittest.main()
