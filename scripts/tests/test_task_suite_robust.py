# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Tests of task_suite.py from its review: odd logs, limits, a stop, a second run, and tasks
with keys of a wrong type. The journeys of the contract are in test_task_suite.py."""
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_suite
from support import commit_all, copy_repo

SKILLS = {"s-one", "s-two"}
# The stand-in writes the log named in FAKE_LOG, or notes that it runs and waits.
AGENT = f"""#!{sys.executable}
import os, pathlib, sys, time
if "FAKE_LOG" in os.environ:
    print(pathlib.Path(os.environ["FAKE_LOG"]).read_text())
else:
    pathlib.Path(os.environ["FAKE_PIDS"], str(os.getpid())).write_text(os.getcwd())
    time.sleep(60)
"""


def line(kind, *content, **more):
    return {"type": kind, "message": {"content": list(content)}, **more}


def use(name, number="1", **given):
    return line("assistant", {"type": "tool_use", "id": number, "name": name, "input": given})


def answer(number="1", **more):
    return line("user", {"type": "tool_result", "tool_use_id": number, **more})


def init(*skills):
    return {"type": "system", "subtype": "init", "skills": list(skills)}


DONE = {"type": "result", "subtype": "success", "is_error": False, "total_cost_usd": 0.5}
LIMIT = {"type": "result", "subtype": "error_max_budget_usd", "is_error": True}


class LogTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "project"
        self.folder.mkdir()

    def log(self, *events):
        raw = "\n".join(map(json.dumps, events)).encode()
        return task_suite.Log(raw, self.folder, SKILLS)

    def verdict(self, *events, arm="with", status=0, timed_out=False):
        return self.log(*events).verdict(arm, status, timed_out)

    def test_values_of_a_wrong_type_do_not_stop_the_run(self):
        """STK-015: a log is untrusted."""
        for event in (use("Skill", skill=["s-one"]), use("Skill", skill={"a": 1}),
                      use("Read", file_path=7), use("Glob", pattern=[".."]),
                      line("assistant", "text", 5, None), {"type": "user", "message": 3},
                      {"type": ["user"]}, {"type": "result", "usage": 4},
                      {"type": "result", "total_cost_usd": 10 ** 400},
                      {"type": "result", "total_cost_usd": float("nan")}):
            with self.subTest(event=event):
                self.assertEqual(self.verdict(init(*SKILLS), event, DONE), ("success", None))

    def test_a_path_that_cannot_be_resolved_is_outside(self):
        """STK-014"""
        for path in ("a\0b", "\ud800"):
            events = init(*SKILLS), use("Read", file_path=path), answer(), DONE
            with self.subTest(path=ascii(path)):
                self.log(*events)
        self.assertEqual(self.verdict(init(*SKILLS), use("Read", file_path="a\0b"), answer(),
                                      DONE), (None, "left its folder"))

    def test_what_takes_precedence_over_a_limit(self):
        """STK-016: only an access outside and skills in the wrong arm."""
        outside = use("Read", file_path="../x"), answer()
        for limit in ({"timed_out": True}, {}):
            with self.subTest(limit=limit):
                ending = "time limit" if limit else "cost limit"
                self.assertEqual(self.verdict(init(), LIMIT, **limit), (ending, None))
                self.assertEqual(self.verdict(init("s-one"), LIMIT, arm="without", **limit),
                                 (None, "skills offered in the wrong group"))
                self.assertEqual(self.verdict(init(*SKILLS), *outside, LIMIT, **limit),
                                 (None, "left its folder"))

    def test_other_endings(self):
        """STK-016"""
        self.assertEqual(self.verdict(init("s-one"), DONE), (None, "skills missing"))
        self.assertEqual(self.verdict(status=3), (None, "exit 3"))
        self.assertEqual(self.verdict(init(*SKILLS)), (None, "log unreadable"))
        refused = use("Read", file_path="/etc/hosts"), answer(is_error=True)
        self.assertEqual(self.verdict(init(*SKILLS), *refused, DONE), ("success", None))


class FormTest(unittest.TestCase):
    def test_a_key_of_a_wrong_type_is_a_message(self):
        """STK-008, STK-010"""
        good = (task_suite.TASKS / "new-idea" / "task.toml").read_text("utf-8")
        changes = [('rule = "RMP-047"', 'rule = ["RMP-047"]'), ('rule = "RMP-047"', "rule = 3"),
                   ("standards = [", 'standards = [["a"], '), ("list-in-readme = [", "list-in-readme = [[1], "),
                   ("[misses]", '[removed]\nreference = [["a"]]\n[misses]'),
                   ('id = "own-file"', "id = 5"), ('skill = "s-roadmap"', "skill = []")]
        rules, retired = task_suite.bundle_rules()
        with tempfile.TemporaryDirectory() as tmp:
            old, task_suite.TASKS = task_suite.TASKS, Path(tmp)
            self.addCleanup(setattr, task_suite, "TASKS", old)
            task_suite.shutil.copytree(old / "new-idea", Path(tmp) / "new-idea")
            for a, b in changes:
                self.assertIn(a, good)
                changed = "extra = 1\n" + good.replace(a, b, 1)  # two problems at once
                (Path(tmp) / "new-idea/task.toml").write_text(changed, "utf-8")
                with self.subTest(change=b):
                    found = task_suite.check_task("new-idea", task_suite.bundle_skills(),
                                                  task_suite.standard_names(), rules, retired)
                    self.assertTrue(any("wrong type" in p for p in found), found)

    def test_files_of_python_are_no_part_of_a_start(self):
        """STK-017: running the tests of a start does not change the task."""
        with tempfile.TemporaryDirectory() as tmp:
            old, task_suite.TASKS = task_suite.TASKS, Path(tmp)
            self.addCleanup(setattr, task_suite, "TASKS", old)
            task_suite.shutil.copytree(old / "new-idea", Path(tmp) / "new-idea")
            task = task_suite.Task("new-idea")
            task.load()
            before = task.digest()
            (task.start / "booking/__pycache__").mkdir()
            (task.start / "booking/__pycache__/mail.pyc").write_bytes(b"x")
            self.assertEqual(task.digest(), before)
            (task.start / "new.txt").write_text("x")
            self.assertNotEqual(task.digest(), before)


class ProcessTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.tmp = Path(tmp.name)
        cls.repo = copy_repo(cls.tmp / "repo", with_git=True)
        (cls.tmp / "bin").mkdir()
        (cls.tmp / "bin/claude").write_text(AGENT)
        (cls.tmp / "bin/claude").chmod(0o755)
        commit_all(cls.repo)

    def setUp(self):
        self.out = self.tmp / self.id().rsplit(".", 1)[-1]
        self.pids = self.tmp / (self.out.name + "-pids")
        self.pids.mkdir()

    def start(self, *args, **env):
        return subprocess.Popen(
            [sys.executable, str(self.repo / "scripts/tests/task_suite.py"), "run", "--out",
             str(self.out), "--task", "new-idea", "--runs", "1", *args], text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            env={**os.environ, "PATH": f"{self.tmp / 'bin'}:{os.environ['PATH']}",
                 "FAKE_PIDS": str(self.pids), **env})

    def wait_for(self, count):
        end = time.monotonic() + 30
        while len(list(self.pids.iterdir())) < count:
            self.assertLess(time.monotonic(), end, "the stand-in did not start")
            time.sleep(0.05)
        return [int(p.name) for p in self.pids.iterdir()]

    def test_a_stop_ends_the_agents_and_keeps_their_cost(self):
        """STK-012, STK-016, STK-018: no agent runs on, no folder stays, and the unknown
        cost is named. A second run in the same folder is refused meanwhile."""
        first = self.start()
        pids = self.wait_for(2)
        folders = [Path(p.read_text()) for p in self.pids.iterdir()]
        second = self.start()
        _, err = second.communicate(timeout=30)
        self.assertEqual(second.returncode, 1)
        self.assertIn("in use", err)
        first.send_signal(signal.SIGTERM)
        _, err = first.communicate(timeout=30)
        self.assertEqual(first.returncode, 1, err)
        self.assertNotIn("Traceback", err)
        for pid in pids:
            with self.assertRaises(ProcessLookupError):
                os.kill(pid, 0)
        self.assertFalse(any(f.exists() for f in folders))
        out, _ = self.start("--dry-run").communicate(timeout=30)
        self.assertIn("at least 0.00 USD, 2 attempts with unknown cost", out)
        self.assertIn("2 missing of 2", out)

    def test_out_is_a_file(self):
        """STK-012"""
        self.out.write_text("mine")
        done = self.start()
        _, err = done.communicate(timeout=30)
        self.assertEqual(done.returncode, 1)
        self.assertNotIn("Traceback", err)
        self.assertEqual(self.out.read_text(), "mine")


if __name__ == "__main__":
    unittest.main()
