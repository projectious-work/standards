# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Tests of scripts/check, the entry point of this repository (VER-067), in a clone whose
slow checks are replaced."""
import subprocess, sys, tempfile, unittest
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import SCRIPTS, commit_all, copy_repo, git, run

SLOW = "\nif __name__ == \"__main__\":"
KEY = "AKIA" + "ABCDEFGHIJKLMNOP"


class CheckScriptTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp, self.repo = Path(tmp.name), Path(tmp.name) / "repo"
        copy_repo(self.repo)
        script = self.repo / "scripts/check"
        fast = "CHECKS.update({c: lambda base: 5 for c in CHECKS if c not in ('secrets', 'lint')})\n"
        script.write_text(script.read_text().replace(SLOW, "\n" + fast + SLOW))
        commit_all(self.repo)
        self.merged()
        git(self.repo, "switch", "-q", "-c", "fix/a")

    def merged(self):
        git(self.repo, "update-ref", "refs/remotes/origin/main", "HEAD")

    def change(self, name="docs/a.md", text="a\n"):
        (self.repo / name).write_text(text)
        commit_all(self.repo)

    def check(self, *args):
        return run(self.repo / "scripts/check", *args, cwd=self.repo)

    def proves(self, *lines, args=("merge",)):
        r = self.check(*args)
        self.assertEqual(r.returncode, 0, r.stderr)
        for line in lines:
            self.assertIn(line, r.stdout)
        path = self.tmp / "proof.txt"
        path.write_text(r.stdout)
        judged = run(self.repo / "scripts/standards.py", "check-plan", args[0], "--proof", path,
                     cwd=self.repo)
        self.assertEqual(judged.returncode, 0, judged.stdout)
        return r

    def refuses(self, text, *args):
        r = self.check(*args)
        self.assertEqual((r.returncode, r.stdout), (1, ""), r.stderr)
        self.assertIn(text, r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        return r.stderr

    def test_the_subject_of_a_check_decides(self):
        self.change()
        lines = ("Check: docs passed 5\n", "Check: risk not-applicable: ",
                 "Check: compatibility not-applicable: ")
        self.proves(*lines)
        self.merged()   # the same after the merge, compared with the commit before
        self.proves(*lines)

    def test_a_moved_file_counts_at_both_places(self):
        git(self.repo, "mv", "scripts/tests/browser/operated_page.js", "docs/page.js")
        commit_all(self.repo)
        self.proves("Check: risk passed 5\n")

    def test_a_push_prints_no_proof(self):
        (self.repo / "new.txt").write_text("not committed")
        r = self.check("push")
        self.assertEqual((r.returncode, r.stdout), (0, ""), r.stderr)

    def test_a_dirty_work_tree_gives_no_proof(self):
        git(self.repo, "config", "status.showUntrackedFiles", "no")
        (self.repo / "new.txt").write_text("not committed")
        self.refuses("the work tree differs from the commit", "merge")

    def test_a_credential_in_an_earlier_commit_is_found(self):
        self.change(text=KEY)
        self.refuses("docs/a.md:1: looks like a credential", "push")
        self.change()
        self.assertNotIn(KEY, self.refuses("adds what looks like a credential", "push"))

    def test_what_can_be_skipped_is_judged_before_anything_runs(self):
        self.change()
        for occasion, skip, text in (
                ("push", ("secrets", "Dana", "x"), "secrets: belongs to the core"),
                ("release", ("tests", "Dana", "x"), "tests: belongs to the core"),
                ("merge", ("docs", "Dana", "x\nCheck: platforms passed 3"), "is not one line"),
                ("merge", ("docs", "a: b", ""), "line "),
                ("merge", ("build", "Dana", "x"), "names no check that is due: build")):
            with self.subTest(skip=skip):
                self.assertNotIn("lint ...", self.refuses(text, occasion, "--skip", *skip))
        self.proves("Check: docs skipped by Dana: ticket 8\n",
                    args=("merge", "--skip", "docs", "Dana", "ticket 8"))

    def test_a_value_of_the_project_applies(self):
        path = self.repo / "standards.toml"
        self.change("standards.toml", path.read_text() + '\n[checks.merge]\nlint = "changed"\n')
        self.proves("Check: lint passed ")

    def test_a_check_that_the_change_switches_off_is_still_due(self):
        path = self.repo / "standards.toml"
        self.change("standards.toml", path.read_text() + '\n[checks.merge]\nlint = "never"\n')
        r = self.proves("Check: lint passed ")
        self.assertIn("weaker here: lint: never, but always in refs/remotes/origin/main", r.stderr)
        git(self.repo, "tag", "origin/main")   # a tag of this name does not count
        self.assertIn("weaker here: lint", self.proves("Check: lint passed ").stderr)
        r = self.check("merge", "--base", "HEAD")
        self.assertIn("compared with: HEAD (", r.stderr)
        self.assertNotIn("lint", r.stdout)

    def test_a_clone_without_the_target_branch(self):
        self.change()
        git(self.repo, "update-ref", "-d", "refs/remotes/origin/main")
        r = self.proves("Check: docs passed ", "Check: risk passed ")
        self.assertIn("no branch of origin for merge, so nothing is compared", r.stderr)
        self.assertIn("compared with: nothing", r.stderr)

    def test_one_run_shows_every_class_that_fails(self):
        tests = self.tmp / "tests"
        tests.mkdir()
        case = "import unittest\nclass T(unittest.TestCase):\n    def test(self): self.assertTrue(%s)\n"
        for n, good in enumerate((0, 1, 1, 1, 1, 1, 1, 0)):
            (tests / f"test_{n}.py").write_text(case % good)
        loader = SourceFileLoader("check_script", str(SCRIPTS / "check"))
        check = module_from_spec(spec_from_loader("check_script", loader))
        loader.exec_module(check)
        check.TESTS = str(tests)
        with self.assertRaisesRegex(check.Failed, "^2 of 8 test classes failed .*: test_0.T, test_7.T\n"):
            check.run_tests(sys.executable)
        for n in (0, 7):
            (tests / f"test_{n}.py").write_text(case % True)
        self.assertEqual(check.run_tests(sys.executable), 8)

    def test_the_hook_runs_the_checks_of_a_push(self):
        remote = self.tmp / "remote.git"
        subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True)
        git(self.repo, "config", "core.hooksPath", ".githooks")
        self.change(text=KEY)
        r = git(self.repo, "push", str(remote), "fix/a", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("looks like a credential", r.stderr)


if __name__ == "__main__":
    unittest.main()
