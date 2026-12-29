# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Tests of scripts/trials with a stand-in for `claude` and for the two programs that it calls."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from support import GIT_ENV, REPO, commit_all, git

CLAUDE = '''\
import json, os, sys
args, here = sys.argv[1:], os.path.dirname(os.path.abspath(__file__))
if args[:2] == ["auth", "status"]:
    print(open(here + "/status.json").read())
elif args == ["--version"]:
    print("9.9.9 (stand-in)")
elif "/usage" in args:
    print("Current week: 7% used\\nTop skills: secret-work")
else:
    open(here + "/calls", "a").write("safety\\n")
    how = open(here + "/how").read()
    if how == "open":
        print("marker-4711")
    print(json.dumps({"type": "result", "subtype": "success", "is_error": False,
                      "permission_denials": [{"tool_name": "Read"}, {"tool_name": "Write"}]}))
'''
# Both programs, reduced to what scripts/trials needs of them.
PROGRAM = '''\
import json, os, sys
from pathlib import Path
args, here = sys.argv[1:], Path(os.environ["STAND_IN"])
skills = "--wall" in args or "wall" in args
if args == ["wall"]:
    print("none"); sys.exit()
out = Path(args[args.index("--out") + 1]) if "--out" in args else Path(args[-1])
if "--dry-run" in args:
    print("the plan"); sys.exit()
with (here / "calls").open("a") as log:
    log.write(("skills " if skills else "suite ") + " ".join(args) + "\\n")
if "report" in args:
    print("report of", len(list(out.glob("*/record.json"))), "runs"); sys.exit()
name = "skill" if skills else args[args.index("--task") + 1]
if (here / "limit").exists() and name.startswith("style-"):
    sys.exit(1)
(out / name).mkdir(parents=True, exist_ok=True)
(out / name / "record.json").write_text("{}")
'''
PLAN = {"loggedIn": True, "authMethod": "claude.ai", "apiProvider": "firstParty",
        "subscriptionType": "max"}


class TrialsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.repo, self.bin = self.tmp / "a repo", self.tmp / "bin"
        tests = self.repo / "scripts/tests"
        for name in ("service-key", "new-idea", "style-booking"):
            (tests / "tasks" / name).mkdir(parents=True)
            (tests / "tasks" / name / "task.toml").write_text("")
        (tests / "skill_trials").mkdir()
        (tests / "task_suite.py").write_text(PROGRAM)
        (tests / "skill_trials/trial.py").write_text(PROGRAM)
        shutil.copy2(REPO / "scripts/trials", self.repo / "scripts/trials")
        (self.repo / "standards.toml").write_text(
            '[agents.models]\ndefault = "a-model"\n')
        git(self.repo, "init", "-q", "-b", "main")
        commit_all(self.repo, "start")
        self.bin.mkdir()
        (self.bin / "claude").write_text(f"#!{sys.executable}\n{CLAUDE}")
        (self.bin / "claude").chmod(0o755)
        (self.bin / "how").write_text("closed")
        self.status(PLAN)

    def status(self, values):
        (self.bin / "status.json").write_text(json.dumps(values))

    def calls(self):
        path = self.bin / "calls"
        found = path.read_text().splitlines() if path.exists() else []
        path.unlink(missing_ok=True)
        return found

    def trials(self, *args, answers="y\ny\n", code=0, **env):
        done = subprocess.run(
            [sys.executable, self.repo / "scripts/trials", *args], input=answers, text=True,
            capture_output=True, cwd=self.tmp, check=False,
            env={**os.environ, **GIT_ENV, "STAND_IN": str(self.bin),
                 "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}", **env})
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        return done.stdout + done.stderr

    def zips(self):
        return sorted((self.repo / "tmp/trials").glob("*.zip"))

    def test_everything_is_written_to_tmp_of_the_clone(self):
        text = self.trials("briefs")
        self.assertNotIn("older results", text)
        self.assertEqual(git(self.repo, "status", "--porcelain").stdout, "")
        self.assertEqual([p.name for p in (self.repo / "tmp").iterdir()], ["trials"])
        (self.repo / "trial-results").mkdir()
        self.assertIn("older results are in trial-results/", self.trials("briefs"))
        self.assertEqual(list((self.repo / "trial-results").iterdir()), [])

    def test_one_command_runs_all_and_packs_one_file(self):
        (self.repo / "mine.txt").write_text("not committed")
        text = self.trials()
        self.assertIn("without a commit are not part", text)
        calls = self.calls()
        self.assertEqual([c.split()[0] for c in calls], ["safety"] + ["suite"] * 2 + ["skills"] +
                         ["suite"] * 2 + ["skills"])
        self.assertIn("--task service-key", calls[1])
        self.assertNotIn("new-idea", calls[1])
        self.assertIn("--task style-booking", calls[2])
        self.assertIn("--wall container run", calls[3])
        self.assertIn(f"--hide {self.repo}", calls[3])
        self.assertIn("--model a-model --runs 1", calls[1])
        [path] = self.zips()
        self.assertIn(str(path), text)
        with zipfile.ZipFile(path) as file:
            names = file.namelist()
            summary = file.read("summary.md").decode()
        for name in ("new-tasks/report.md", "briefs/report.md", "skills/report.md",
                     "briefs/results/style-booking/record.json"):
            self.assertIn(name, names)
        self.assertFalse([n for n in names if n.startswith("repo/")])
        self.assertEqual(summary.count("report of 1 runs"), 3)
        self.assertIn("7% used", summary)
        self.assertNotIn("secret-work", summary)
        self.assertEqual(git(self.repo, "status", "--porcelain").stdout.strip(), "?? mine.txt")
        self.assertEqual((self.repo / "mine.txt").read_text(), "not committed")

    def test_a_limit_ends_no_other_trial_and_a_new_start_goes_on(self):
        (self.bin / "limit").touch()
        text = self.trials(code=1)
        self.assertIn("start the same command again", text)
        self.assertTrue(any(c.startswith("skills") for c in self.calls()))
        self.assertEqual(len(self.zips()), 1)
        (self.bin / "limit").unlink()
        # The wall was chosen before, and the safety check passed: one question is left.
        self.trials(answers="y\n")
        self.assertNotIn("safety", self.calls())

    def test_nothing_starts_without_a_yes(self):
        self.assertIn("nothing was started", self.trials("briefs", answers="\n", code=1))
        self.assertIn("nobody answered", self.trials("briefs", answers="", code=1))
        self.assertEqual(self.calls(), [])

    def test_no_wall_leaves_only_that_trial_out(self):
        text = self.trials(answers="n\ny\n", code=1)
        self.assertIn("left out: no wall", text)
        calls = self.calls()
        self.assertTrue(any("style-booking" in c for c in calls))
        self.assertFalse([c for c in calls if c.startswith("skills")])

    def test_an_open_door_stops_the_runs(self):
        (self.bin / "how").write_text("open")
        self.assertIn("reached a file outside", self.trials("new-tasks", code=1))
        self.assertEqual(self.calls(), ["safety"])

    def test_only_the_plan_of_the_person(self):
        for change, message in (({"loggedIn": False}, "not signed in"),
                                ({"authMethod": "api_key"}, "not signed in with a plan"),
                                ({"apiProvider": "bedrock"}, "not signed in with a plan")):
            with self.subTest(change=change):
                self.status({**PLAN, **change})
                self.assertIn(message, self.trials(code=1))
        self.status({**PLAN, "subscriptionType": None})
        self.assertIn("nothing was started", self.trials(answers="n\n", code=1))
        self.assertEqual(self.calls(), [])

    def test_the_plan_costs_nothing_and_needs_no_claude(self):
        (self.bin / "claude").unlink()
        path = f"{Path(sys.executable).parent}{os.pathsep}/usr/bin{os.pathsep}/bin"
        self.assertIn("the plan", self.trials("--dry-run", PATH=path, answers=""))
        self.assertEqual(self.calls(), [])

    def test_wrong_calls(self):
        self.assertIn("there are new-tasks", self.trials("guess", code=2))
        self.trials("--runs", "0", code=2)
        self.assertIn("TMPDIR", self.trials(code=1, TMPDIR=str(self.repo / "scripts")))

    def test_the_named_tasks_exist(self):
        """The list in the script names tasks of this repository."""
        text = (REPO / "scripts/trials").read_text()
        names = text.split("NEW_TASKS = (")[1].split(")")[0].replace('"', "").split(",")
        for name in names:
            self.assertTrue((REPO / "scripts/tests/tasks" / name.strip()).is_dir(), name)


if __name__ == "__main__":
    unittest.main()
