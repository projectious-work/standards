# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Acceptance tests of the command check-plan (feature specification
standards-check-matrix@v2), in temporary repositories."""
import datetime, os, re, shutil, sys, tempfile, tomllib, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import REPO, commit_all, copy_repo, git, init_repo, run, standards

SPEC = REPO / "docs/specs/standards-check-matrix/v2"
CATALOG = tomllib.loads((SPEC / "interfaces.toml").read_text())
OCCASIONS = [o["id"] for o in CATALOG["occasion"]]
CHECKS = [c["id"] for c in CATALOG["check"]]
SETTINGS = 'schema = 1\n\n[repository]\nprofiles = ["cli"]\n{exceptions}\n[approval]\nmode = "owner"\n'
TABLE = '\n[checks]\nrunner = "check.sh"\n'
MERGE = {"secrets": "passed 312", "lint": "passed 96", "tests": "passed 418",
         "standards": "passed 7", "docs": "not-applicable: no document changed",
         "risk": "not-applicable: no adapter changed",
         "compatibility": "not-applicable: no interface changed",
         "dependencies": "not-applicable: no lock file changed"}
RELEASE = {**{c: "passed 3" for c in CHECKS}, "performance": "not-applicable: no target"}


def day(offset):
    return (datetime.date.today() + datetime.timedelta(days=offset)).isoformat()


def exception(expires, rule="VER-066"):
    return (f'exceptions = [{{ rule = "{rule}", reason = "no tests yet", '
            f'approved_by = "Dana", expires = "{expires}" }}]\n')


class PlanTest(unittest.TestCase):
    """A consumer repository with the bundle of this work tree."""

    @classmethod
    def setUpClass(cls):
        cls.shared = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.shared.cleanup)
        root = Path(cls.shared.name)
        cls.source = root / "source"
        copy_repo(cls.source)
        (cls.source / "standards.toml").write_text(SETTINGS.format(exceptions=""))
        commit_all(cls.source)
        cls.template = root / "app"
        init_repo(cls.template)
        (cls.template / "standards.toml").write_text(SETTINGS.format(exceptions=""))
        (cls.template / "check.sh").write_text("#!/bin/sh\ntouch ran\n")
        r = run(cls.source / "scripts/standards.py", "install", cls.template,
                "--allow-unreleased", cwd=cls.source)
        assert r.returncode == 0, r.stdout + r.stderr
        commit_all(cls.template)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.app = self.tmp / "app"
        shutil.copytree(self.template, self.app, symlinks=True)

    # helpers

    def tool(self, *args, cwd=None):
        return run(self.app / ".standards/standards.py", *args, cwd=cwd or self.app)

    def plan(self, *args):
        return self.tool("check-plan", *args)

    def settings(self, table=TABLE, exceptions="", commit=True):
        (self.app / "standards.toml").write_text(SETTINGS.format(exceptions=exceptions) + table)
        if commit:
            commit_all(self.app)

    def tree(self, ref="HEAD"):
        return git(self.app, "rev-parse", f"{ref}^{{tree}}").stdout.strip()

    def text(self, results=MERGE, occasion="merge", tree=None, **changed):
        """A proof; a changed result of None leaves its line out."""
        results = {**results, **changed}
        return "\n".join([f"Checks: {occasion} {tree or self.tree()}",
                          *(f"Check: {c} {r}" for c, r in results.items() if r)]) + "\n"

    def judge(self, text, occasion="merge"):
        path = self.tmp / "proof.txt"
        path.write_bytes(text if isinstance(text, bytes) else text.encode())
        return self.plan(occasion, "--proof", path)

    def accepted(self, r):
        self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout + r.stderr)
        return r.stdout

    def errors(self, r, *expected, count=None):
        """The findings contain these texts, in this order, and no others."""
        self.assertEqual((r.returncode, r.stderr), (1, ""), r.stdout + r.stderr)
        lines = r.stdout.splitlines()
        self.assertEqual(len(lines), len(expected) if count is None else count, r.stdout)
        for line, text in zip(lines, expected):
            self.assertTrue(line.startswith("error: "), line)
            self.assertIn("; fix: ", line)
            self.assertIn(text, line)
        return r.stdout


class ReadTheMatrixTest(PlanTest):
    def test_p1_1_the_defaults(self):
        shown = (SPEC.parent / "v1/design/matrix.txt").read_text().split("\n", 1)[1]
        self.assertEqual(self.accepted(self.plan()), shown)
        self.assertEqual(self.accepted(self.plan("push")),
                         "secrets always\nlint always\ntests changed\n")

    def test_p1_1_the_data_equals_the_contract(self):
        data = tomllib.loads((REPO / "standards/checks.toml").read_text())
        self.assertEqual(data["occasions"], OCCASIONS)
        for row, wanted in zip(data["check"], CATALOG["check"], strict=True):
            for preset in ("standard", "light"):
                self.assertEqual(list(row[preset].values()), wanted[preset], row["id"])
            for key in ("id", "title", "rule", "core", "may_be_empty"):
                self.assertEqual(row.get(key), wanted.get(key), row["id"])

    def test_p1_2_the_light_preset(self):
        self.settings(TABLE + 'preset = "light"\n')
        self.assertEqual(self.accepted(self.plan("push")), "secrets always\n")
        due = [line.split()[0] for line in self.accepted(self.plan("release")).splitlines()]
        self.assertEqual(due, ["secrets", "lint", "tests", "dependencies", "build"])
        self.assertTrue(self.accepted(self.plan()).startswith("preset: light\n"))

    def test_p1_3_a_changed_value(self):
        self.settings(TABLE + '[checks.push]\ntests = "always"\n', commit=False)
        self.assertIn("tests always\n", self.accepted(self.plan("push")))
        self.assertTrue(self.accepted(self.plan()).startswith(
            "preset: standard, 1 values changed in standards.toml\n"))

    def test_p1_4_both_modes_without_a_change_and_without_git(self):
        r = run(self.source / "scripts/standards.py", "check-plan", cwd=self.source)
        self.assertEqual(self.accepted(r), self.accepted(self.plan()))
        self.assertEqual(git(self.app, "status", "--porcelain").stdout, "")
        shutil.rmtree(self.app / ".git")
        self.accepted(self.plan())
        self.accepted(self.plan("merge"))


class ChangeTheMatrixTest(PlanTest):
    def test_p2_1_outside_the_core_no_exception(self):
        self.settings(TABLE + '[checks.release]\ndocs = "never"\n')
        self.assertEqual(self.tool("check").returncode, 0, self.tool("check").stdout)
        self.assertNotIn("docs", self.accepted(self.plan("release")))

    def test_p2_2_the_core_needs_an_exception(self):
        weak = TABLE + '[checks.merge]\ntests = "changed"\n'
        for exceptions, applies in (("", False), (exception(day(-1)), False),
                                    (exception(day(9), "VER-017"), False),
                                    (exception(day(0)), True)):
            with self.subTest(exceptions):
                self.settings(weak, exceptions)
                r = self.tool("check")
                finding = ("error: standards.toml: checks.merge.tests: changed is weaker than "
                           "the core; fix: remove it, or add a reviewed exception to VER-066 "
                           "(PRF-005)\n")
                self.assertEqual(finding in r.stdout, not applies, r.stdout)
                self.assertEqual(r.returncode, 0 if applies else 1)
                self.assertIn(f"tests {'changed' if applies else 'always'}\n",
                              self.accepted(self.plan("merge")))
                self.assertEqual("values changed" in self.plan().stdout, applies)
                r = self.judge(self.text(tests="not-applicable: no program changed"))
                self.assertEqual(r.returncode, 0 if applies else 1, r.stdout)

    def test_p2_2_the_value_of_the_preset_is_no_change(self):
        self.settings(TABLE + '[checks.push]\nlint = "always"\n')
        self.assertTrue(self.accepted(self.plan()).startswith("preset: standard\n"))

    def test_p2_3_the_schema(self):
        for table, text in (("\n[checks]\n", "missing required key 'runner'"),
                            (TABLE + '[checks.push]\ntypo = "always"\n', "checks.push.typo"),
                            (TABLE + '[checks.push]\ntests = "sometimes"\n', "'sometimes'"),
                            (TABLE + '[checks.deploy]\n', "checks.deploy"),
                            (TABLE + 'preset = "none"\n', "checks.preset"),
                            ('\n[checks]\nrunner = "/bin/sh"\n', "checks.runner"),
                            ('\n[checks]\nrunner = "a/../../b"\n', "checks.runner")):
            with self.subTest(table):
                self.settings(table)
                for r in (self.tool("check"), self.plan(), self.plan("merge")):
                    self.assertEqual(r.returncode, 1)
                    self.assertIn(text, r.stdout)

    def test_p2_3_the_entry_point(self):
        (self.tmp / "outside").write_text("")
        (self.app / "folder").mkdir()
        os.symlink(self.tmp / "outside", self.app / "link")
        for name in ("missing", "folder", "link", "x" * 300):
            with self.subTest(name):
                self.settings(TABLE.replace("check.sh", name))
                self.assertIn(f"error: standards.toml: checks.runner: {name} is no file in this "
                              "repository; fix: ", self.tool("check").stdout)
        self.settings()
        for args in (["check"], ["check-plan"], ["check-plan", "merge"]):
            self.assertEqual(self.tool(*args).returncode, 0)
        self.assertFalse((self.app / "ran").exists())

    def test_p2_3_a_table_without_the_data(self):
        self.settings()
        (self.app / ".standards/checks.toml").unlink()
        self.assertIn("error: standards.toml: checks: the installed standards have no "
                      "checks.toml; fix: ", self.tool("check").stdout)


class ProofTest(PlanTest):
    def test_p3_1_the_proof_of_the_design(self):
        r = self.judge(self.text(docs="skipped by Dana: the link checker is broken, ticket 88"))
        self.assertEqual(self.accepted(r), (
            f"checks: merge, tree {self.tree()[:12]}: accepted (4 passed, 3 not applicable, "
            "1 skipped)\n  skipped: docs by Dana: the link checker is broken, ticket 88\n"
            "compared with: nothing\n"))

    def test_p3_2_a_squash_merge_keeps_the_proof(self):
        self.settings()
        git(self.app, "switch", "-q", "-c", "fix/a")
        (self.app / "a.txt").write_text("a")
        commit_all(self.app)
        proof = self.text()
        git(self.app, "switch", "-q", "main")
        git(self.app, "merge", "-q", "--squash", "fix/a")
        git(self.app, "commit", "-q", "-m", f"fix: a (#1)\n\nText.\n\n{proof}\nTrailer: x")
        self.accepted(self.plan("merge", "--commit", "main"))
        git(self.app, "reset", "-q", "--hard", "HEAD~1")
        (self.app / "b.txt").write_text("b")
        commit_all(self.app)
        git(self.app, "merge", "-q", "--squash", "fix/a")
        git(self.app, "commit", "-q", "-m", f"fix: a (#1)\n\n{proof}")
        self.errors(self.plan("merge", "--commit", "main"), f"belongs to other files (tree {proof[14:26]}, here "
                    f"{self.tree()[:12]}); fix: run the checks on this commit")

    def test_p3_2_the_settings_of_the_commit_count(self):
        self.settings(TABLE + '[checks.merge]\ndocs = "always"\n')
        self.settings(commit=False)
        self.errors(self.judge(self.text()), "docs: was not run, but always runs at merge")

    def test_p3_3_each_fault_once_in_one_run(self):
        text = self.text(secrets=None, tests="not-applicable: a hurry") + "Check: lint passed 2\n"
        self.errors(self.judge(text), "check-plan: secrets: has no result",
                    "check-plan: lint: has more than one result",
                    "check-plan: tests: was not run, but always runs at merge")

    def test_p3_3_a_broken_line_is_named_once(self):
        for check, result in (("tests", "pased 418"), ("tests", "failed"), ("lint", "passed 0"),
                              ("lint", "passed 007"), ("lint", "passed ٣"), ("lint", "passed"),
                              ("lint", "passed 1234567890"), ("docs", "not-applicable"),
                              ("docs", "not-applicable: "), ("docs", "skipped: no time"),
                              ("docs", "skipped by : no time"), ("docs", "passed 0:  x"),
                              ("docs", f"skipped by Dana: {'x' * 201}"),
                              ("docs", f"skipped by {'x' * 201}: a")):
            with self.subTest(result=result):
                self.errors(self.judge(self.text(**{check: result})), "check-plan: line ")
        self.errors(self.judge(self.text(unknown="passed 1")), "check-plan: line 10: ")
        self.accepted(self.judge(self.text(docs=f"skipped by {'x' * 200}: {'y' * 200}")))

    def test_p3_3_an_empty_check_is_shown(self):
        out = self.accepted(self.judge(self.text(docs="passed 0: no documents")))
        self.assertIn("(5 passed, 3 not applicable, 0 skipped)\n  empty: docs: no documents\n",
                      out)

    def test_p3_4_what_can_be_skipped(self):
        skip = "skipped by Dana: urgent fix"
        for occasion, results, check, ok in (
                ("merge", MERGE, "tests", True), ("merge", MERGE, "docs", True),
                ("merge", MERGE, "secrets", False), ("release", RELEASE, "tests", False),
                ("release", RELEASE, "docs", True), ("release", RELEASE, "dependencies", False),
                ("release-lts", RELEASE, "tests", False), ("release", RELEASE, "secrets", False)):
            with self.subTest(occasion=occasion, check=check):
                r = self.judge(self.text(results, occasion, **{check: skip}), occasion)
                if ok:
                    self.accepted(r)
                else:
                    self.errors(r, f"{check}: belongs to the core and cannot be skipped at "
                                f"{occasion}")

    def test_p3_4_an_exception_lifts_the_core(self):
        self.settings(TABLE + '[checks.release]\ntests = "changed"\n', exception(day(0)))
        self.accepted(self.judge(self.text(RELEASE, "release", tests="skipped by Dana: none yet"),
                                 "release"))

    def test_the_order_of_what_is_listed(self):
        out = self.accepted(self.judge("\n".join(reversed(self.text(
            lint="skipped by Zoë: b", docs="passed 0: c", tests="skipped by A: d")
            .splitlines()))))
        self.assertEqual(out.splitlines()[1:], ["  skipped: lint by Zoë: b",
                                                "  skipped: tests by A: d", "  empty: docs: c",
                                            "compared with: nothing"])

    def test_p3_5_nothing_selected_in_the_core(self):
        self.errors(self.judge(self.text(RELEASE, "release", tests="passed 0: no time"),
                               "release"), "tests: passed 0 items, but belongs to the core")
        self.accepted(self.judge(self.text(RELEASE, "release",
                                           dependencies="passed 0: none declared"), "release"))

    def test_p3_6_a_check_that_was_not_asked_for(self):
        out = self.accepted(self.judge(self.text(platforms="passed 3")))
        self.assertIn("(5 passed, 4 not applicable, 0 skipped)", out)
        self.errors(self.judge(self.text(platforms="passed 3") + "Check: platforms passed 3\n"),
                    "platforms: has more than one result")

    def test_p3_7_another_occasion(self):
        self.errors(self.judge(self.text(occasion="merge-lts", tests=None, tree="0" * 40)),
                    "the proof is for merge-lts, not for merge")


class MisuseTest(PlanTest):
    def test_p4_1_no_usable_text(self):
        proof = self.text()
        self.errors(self.judge("nothing\n"), "holds no line 'Checks: '")
        self.errors(self.judge("Check: tests passed 5\n"), "holds no line 'Checks: '")
        self.errors(self.judge(proof + proof), "holds more than one line 'Checks: '; fix: keep "
                    "the proof of this state only")
        for text in (proof.encode() + b"\xff", proof.encode() + b"x" * 1_000_000):
            self.errors(self.judge(text), "no UTF-8 text, or larger than 1,000,000 bytes; "
                        "fix: name the text with the proof")
        for name in ("missing.txt", self.tmp, "a\nb"):
            self.errors(self.plan("merge", "--proof", name), "is missing, no regular file")
        git(self.app, "commit", "-q", "--allow-empty", "-F",
            self.large(proof))
        self.errors(self.plan("merge", "--commit", "HEAD"), "larger than 1,000,000 bytes")

    def large(self, proof):
        path = self.tmp / "large.txt"
        path.write_text("fix: a\n\n" + proof + ("x" * 99 + "\n") * 10_001)
        return path

    def test_p4_1_no_commit(self):
        for ref in ("unknown", "--all", "", "HEAD:standards.toml"):
            self.errors(self.plan("merge", "--commit", ref), f"check-plan: {ref} names no commit")
        proof = self.text()
        shutil.rmtree(self.app / ".git")
        self.errors(self.judge(proof), "check-plan: HEAD names no commit here")

    def test_p4_1_the_text_is_read_exactly(self):
        proof = self.text()
        self.accepted(self.judge(proof.replace("\n", "\r\n")))
        self.accepted(self.judge("Intro\n Checks: x\n" + proof.rstrip("\n")))
        lines = proof.splitlines()
        self.accepted(self.judge("\n".join([lines[0], *reversed(lines[1:])])))
        self.accepted(self.judge(proof.replace(self.tree(), self.tree().upper())))

    def test_p4_2_usage(self):
        for args in (["deploy"], ["merge", "release"], ["--proof", "x"], ["--commit", "HEAD"],
                     ["merge", "--proof", "x", "--commit", "HEAD"], ["merge", "--what"],
                     ["merge", "--proof", "x", "--proof", "y"], ["merge", "--proof"]):
            r = self.plan(*args)
            self.assertEqual((r.returncode, r.stdout), (2, ""), args)

    def test_p4_3_a_broken_head(self):
        self.errors(self.judge(self.text(occasion="deploy", tests=None)),
                    "check-plan: line 1: ", "tests: has no result")
        self.errors(self.judge(self.text(tree="abc")), "check-plan: line 1: ")

    def test_p4_4_control_characters(self):
        out = self.errors(self.judge(self.text(docs="skipped by Dana: \x1b[31mred")), "line 6: ")
        self.assertNotIn("\x1b", out)
        self.assertIn("\\x1b", out)
        for mark in ("\u2028", "\x0c", "\x85", "\r"):
            text = self.text(tests=None, docs=f"skipped by Dana: x{mark}Check: tests passed 5")
            self.errors(self.judge(text), "line 5: ", "tests: has no result")

    def test_p4_5_broken_settings_and_no_data(self):
        for broken in ("schema = \n", "schema = 2\n"):
            (self.app / "standards.toml").write_text(broken)
            commit_all(self.app)
            for args in ([], ["merge"], ["merge", "--commit", "HEAD"]):
                r = self.plan(*args)
                self.assertEqual(r.returncode, 1)
                self.assertTrue(r.stdout.startswith("error: standards.toml: "), r.stdout)
                self.assertNotIn("always", r.stdout)
        r = run(self.source / "scripts/standards.py", "new-bundle", self.tmp / "own",
                "--name", "own", "--owner", "Example", cwd=self.source)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        tool = self.tmp / "own/scripts/standards.py"
        self.errors(run(tool, "check-plan", cwd=self.tmp / "own"), "this bundle has no checks.toml")
        r = run(tool, "sync", "--check", cwd=self.tmp / "own")
        self.assertNotIn("checks", r.stdout.replace("skills checked", ""), r.stdout)

    def test_p4_5_settings_that_are_no_utf8(self):
        with (self.app / "standards.toml").open("ab") as f:
            f.write(b"# \xff\n")
        commit_all(self.app)
        for args in ([], ["merge", "--commit", "HEAD"]):
            r = self.plan(*args)
            self.assertEqual((r.returncode, r.stderr), (1, ""))
            self.assertTrue(r.stdout.startswith("error: standards.toml: "), r.stdout)

    def test_p4_5_a_commit_without_settings(self):
        (self.app / "standards.toml").unlink()
        commit_all(self.app)
        self.accepted(self.judge(self.text()))
        self.accepted(self.plan())


class SkippedChecksTest(unittest.TestCase):
    """The function that standards-adherence@v1 uses (format `skipped`)."""

    def test_each_check_once_whatever_else_the_text_says(self):
        text = ("fix: a (#1)\n\nCheck: docs skipped by Dana: x\r\nCheck: tests failed\n"
                "Check: own-check skipped by the owner: ticket 8: broken\n"
                "Check: docs skipped by Dana: again\nCheck: lint skipped by : x\n"
                "Check: Lint skipped by Dana: x\nCheck: risk passed 0: skipped by a: b\n"
                " Check: build skipped by Dana: x\nCheck: a\u2028 skipped by Dana: x\n"
                f"Check: {'a' * 65} skipped by Dana: x\nCheck: lint skipped by Dana: a\u2028b")
        self.assertEqual(standards.skipped_checks(text), ["docs", "own-check"])
        self.assertEqual(standards.skipped_checks(""), [])


class DataTest(PlanTest):
    def test_p5_1_each_fault_of_the_data(self):
        path = self.app / ".standards/checks.toml"
        good = path.read_text()
        row = good[good.index('[[check]]\nid = "build"'):]
        for bad in (good.replace("schema = 1", "schema = 2"), good + "typo = 1\n", "x = [",
                    good.replace('"push", ', "", 1), good.replace(row, ""), good + "\n" + row,
                    good.replace('id = "build"', 'id = "deploy"'),
                    good.replace('light = { push = "never", ', "light = { ", 1),
                    good.replace('rule = "VER-062"', 'rule = "VER-999"'),
                    good.replace('core_rule = "VER-066"', 'core_rule = "VER-998"'),
                    good.replace('light = { push = "always"', 'light = { push = "never"', 1)):
            self.assertNotEqual(bad, good)
            path.write_text(bad)
            out = self.tool("check").stdout
            self.assertEqual(out.count("error: .standards/checks.toml: "), 1, out)
        path.write_text(good)
        self.assertNotIn("checks.toml", self.tool("check").stdout)

    def test_p5_2_without_the_table_nothing_changes(self):
        r = self.tool("check")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotIn("checks.", r.stdout + r.stderr)

    def test_the_table_in_the_standard_equals_the_data(self):
        text = (REPO / "standards/software-verification-and-release-engineering.md").read_text()
        rows = re.findall(r"^  \| `([a-z]+)` \| ((?:always|changed|never)\S*(?: \| \S+){4}) \|$",
                          text, re.M)
        matrix = {line.split()[0]: line.split()[1:]
                  for line in self.accepted(self.plan()).splitlines()[2:-1]}
        self.assertEqual({name: cells.split(" | ") for name, cells in rows}, matrix)
        duties = re.search(r"\| Check \| Duties \|\n(.*?)\n\n", text, re.S).group(1)
        self.assertEqual(re.findall(r"^  \| `([a-z]+)` \|", duties, re.M), CHECKS)


class TargetBranchTest(PlanTest):
    """P6: a change that weakens its own checks."""

    def setUp(self):
        super().setUp()
        self.settings(TABLE)
        git(self.app, "switch", "-q", "-c", "work")

    def compared(self, *args, ref="main"):
        return self.plan("merge", "--base", ref, *args)

    def noted(self, r, *notes):
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(r.stderr.splitlines(), [f"note: check-plan: {n}" for n in notes])
        return r.stdout

    def weaker(self, check, here, there):
        return f"{check}: {here} here, but {there} in main; the stronger value applies"

    def base(self):
        return git(self.app, "rev-parse", "main").stdout.strip()[:12]

    def write_proof(self, **changed):
        path = self.tmp / "proof.txt"
        path.write_text(self.text(**changed))
        return path

    def test_p6_1_a_check_that_is_switched_off_stays_due(self):
        """STP-007, STP-025, STP-026, STP-028; the texts of design/target.txt."""
        self.settings(TABLE + '[checks.merge]\nlint = "never"\n')
        design = (SPEC / "design/target.txt").read_text()
        r = self.compared()
        self.assertIn("lint always\n", self.noted(r, self.weaker("lint", "never", "always")))
        self.assertIn(r.stderr, design)
        self.assertNotIn("lint", self.accepted(self.plan("merge")))
        r = self.compared("--proof", self.write_proof(lint=None))
        self.assertEqual((r.returncode, r.stderr.count("\n")), (1, 1), r.stdout + r.stderr)
        self.assertEqual(r.stdout, "error: check-plan: lint: has no result; fix: run the entry "
                         "point with --base main\n")
        self.assertIn(r.stderr + r.stdout, design)
        out = self.accepted(self.compared("--proof", self.write_proof()))
        self.assertTrue(out.endswith("  weaker here: lint: never, but always in main\n"
                                     f"compared with: main ({self.base()})\n"), out)
        self.assertIn("compared with: nothing\n",
                      self.accepted(self.judge(self.text(lint=None))))

    def test_p6_2_a_table_that_is_removed_or_new(self):
        """STP-025: without a table, a side asks for nothing."""
        git(self.app, "switch", "-q", "main")
        self.settings(TABLE + 'preset = "light"\n')
        git(self.app, "switch", "-q", "-C", "work")
        self.settings("")
        r = self.compared()
        self.assertEqual(r.stdout, "secrets always\nlint always\ntests always\n")
        self.assertEqual(r.stderr.count("never here, but always in main"), 3)
        git(self.app, "switch", "-q", "-C", "before", "main~2")   # still without a table
        self.settings(TABLE + 'preset = "light"\n')
        self.assertEqual(self.noted(self.compared(ref="HEAD~1")),
                         "secrets always\nlint always\ntests always\n")

    def test_p6_2_a_stronger_value_needs_no_note(self):
        self.settings(TABLE + '[checks.merge]\ndocs = "always"\n')
        self.assertIn("docs always\n", self.noted(self.compared()))

    def test_p6_3_an_exception_of_the_branch_does_not_count_yet(self):
        """STP-025, STP-027."""
        self.settings(TABLE + '[checks.merge]\ntests = "changed"\n', exception(day(9)))
        proof = self.write_proof(tests="not-applicable: no code changed")
        r = self.compared("--proof", proof)
        self.assertEqual(r.returncode, 1)
        self.assertIn("tests: was not run, but always runs at merge", r.stdout)
        self.accepted(self.compared("--proof", proof, ref="HEAD"))

    def test_p6_4_another_preset(self):
        self.settings(TABLE + 'preset = "light"\n')
        self.noted(self.compared(), self.weaker("standards", "never", "always"),
                   *(self.weaker(c, "never", "changed")
                     for c in ("docs", "risk", "compatibility", "dependencies")))

    def test_p6_5_a_target_that_cannot_be_read(self):
        """STP-010, STP-027, STP-028."""
        self.errors(self.compared(ref="nowhere"), "nowhere names no commit here")
        git(self.app, "tag", "main")
        self.errors(self.compared(), "main has more than one meaning in this clone")
        git(self.app, "tag", "-d", "main")
        for text in ("[checks\n", "checks = 1\n", "a = " + "[" * 5000, None):
            git(self.app, "switch", "-q", "-C", "broken", "main")
            path = self.app / "standards.toml"
            path.write_text(text or "")
            if text is None:   # a directory in the place of the file
                path.unlink()
                path.mkdir()
                (path / "a").write_text("")
            commit_all(self.app)
            git(self.app, "switch", "-q", "work")
            note = ("standards.toml of broken cannot be read, so only the values here count; "
                    "fix: repair it there")
            self.assertIn("lint always\n", self.noted(self.compared(ref="broken"), note))
            r = self.compared("--proof", self.write_proof(), ref="broken")
            self.assertRegex(self.noted(r, note), r"compared with: broken \([0-9a-f]{12}\), whose "
                             r"standards\.toml cannot be read\n$")

    def test_p6_5_names_and_values_of_another_release(self):
        """STP-027: unknown names are left out, unknown values count as always."""
        git(self.app, "switch", "-q", "-C", "newer", "main")
        (self.app / "standards.toml").write_text(
            '[checks]\npreset = "strict"\n[checks.merge]\nmagic = "always"\ndocs = "sometimes"\n'
            '[checks.nightly]\nlint = "always"\n[[repository.exceptions]]\nrule = "VER-066"\n')
        commit_all(self.app)
        git(self.app, "switch", "-q", "work")
        self.assertIn("docs always\nrisk changed\n", self.noted(
            self.compared(ref="newer"),
            "docs: changed here, but always in newer; the stronger value applies"))
        git(self.app, "switch", "-q", "newer")
        (self.app / "standards.toml").write_text(
            '[checks]\npreset = ["light"]\nmerge = 3\n[repository]\nexceptions = [1, '
            '{ rule = [], expires = 2030-01-01 }]\n')
        commit_all(self.app)
        git(self.app, "switch", "-q", "work")
        r = self.compared(ref="newer")
        self.assertEqual((r.returncode, r.stdout.count(" always\n")), (0, len(CHECKS)), r.stderr)

    def test_p6_6_after_the_merge(self):
        """STP-008, STP-019: the target is the commit before the merge."""
        self.settings(TABLE + '[checks.merge]\nlint = "never"\n')
        text = self.text()
        git(self.app, "switch", "-q", "main")
        git(self.app, "merge", "-q", "--squash", "work")
        git(self.app, "commit", "-q", "-m", f"feat: change\n\n{text}")
        self.assertIn("weaker here: lint", self.accepted(
            self.compared("--commit", "main", ref="main^")))
        self.assertNotIn("weaker", self.accepted(self.compared("--commit", "main")))

    def test_p6_7_no_table_on_either_side(self):
        self.settings("")
        self.assertEqual(self.noted(self.compared(ref="main~1")),
                         self.accepted(self.plan("merge")))

    def test_p6_usage(self):
        """STP-009."""
        for args in (["--base", "main"], ["merge", "--base"], ["merge", "--base", "a", "--base", "b"]):
            self.assertEqual(self.plan(*args).returncode, 2, args)


if __name__ == "__main__":
    unittest.main()
