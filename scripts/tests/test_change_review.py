# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Tests of the command change-review (feature specification
standards-change-review@v2, journeys C1 to C4), in temporary repositories."""
import os, shutil, subprocess, sys, tempfile, tomllib, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import SCRIPTS, commit_all, git, init_repo, run

FINDING = '\n[[finding]]\nfile = "{}"\ncase = "{}"\nseverity = "{}"\nstate = "{}"\n'
BEHAVIOR = ('\n[[behavior]]\nfile = "app.py"\nbefore = "sum"\nafter = "average"\n'
            "intended = {}\n")


def copy_data(to):
    """The part of the bundle that change-review reads."""
    (to / "schemas").mkdir(parents=True)
    for name in ("safeguards.toml", "schemas/repository-settings-v1.schema.json"):
        shutil.copy2(SCRIPTS.parent / "standards" / name, to / name)


class ChangeReviewTest(unittest.TestCase):
    """A repository whose branch `work` adds, changes, and deletes one file each."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.repo, self.file = self.tmp / "repo", self.tmp / "review.toml"
        init_repo(self.repo)
        (self.repo / ".git/info/exclude").write_text("scripts/\nstandards/\n.standards/\n")
        (self.repo / "scripts").mkdir()
        self.tool = self.repo / "scripts/standards.py"
        shutil.copy2(SCRIPTS / "standards.py", self.tool)
        copy_data(self.repo / "standards")
        for name in ("app.py", "caller.py", "old.py"):
            self.write(name, "one\n")
        commit_all(self.repo, "start")
        git(self.repo, "branch", "-M", "main")
        git(self.repo, "switch", "-q", "-c", "work")
        self.write("app.py", "two\n")
        self.write("new.py", "new\n")
        (self.repo / "old.py").unlink()
        commit_all(self.repo, "change")

    def write(self, name, text):
        (self.repo / name).write_text(text)

    def call(self, *args, base="main", env=None):
        return run(self.tool, "change-review", "--base", base, *args, cwd=self.repo,
                   env=env)

    def empty(self, **kw):
        r = self.call(**kw)
        self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout)
        return r.stdout

    def files(self, **kw):
        return {f["path"]: f["change"] for f in tomllib.loads(self.empty(**kw))["file"]}

    def filled(self, **kw):
        return self.empty(**kw).replace('state = "open"\n', 'state = "reviewed"\n')

    def check(self, text, **kw):
        self.file.write_text(text, encoding="utf-8")
        return self.call("--check", str(self.file), **kw)

    def passes(self, text, *parts, **kw):
        r = self.check(text, **kw)
        self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout)
        for part in parts:
            self.assertIn(part, r.stdout)
        return r.stdout

    def fails(self, r, *parts):
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        for part in parts:
            self.assertIn(part, r.stdout + r.stderr)
        return r.stdout + r.stderr

    # C1

    def test_empty_record(self):
        """STC-001, STC-004, STC-005, STC-012."""
        record = tomllib.loads(self.empty())
        self.assertEqual([(f["path"], f["change"], f["state"]) for f in record["file"]],
                         [("app.py", "modified", "open"), ("new.py", "added", "open"),
                          ("old.py", "deleted", "open")])
        self.assertEqual(record["head"], git(self.repo, "rev-parse", "HEAD").stdout.strip())
        self.assertEqual(record["base"], git(self.repo, "rev-parse", "main").stdout.strip())
        self.assertEqual(self.empty(), self.empty())
        self.assertEqual(git(self.repo, "status", "--porcelain").stdout, "")

    def test_open_record_fails_with_every_file(self):
        """STC-008, STC-011."""
        out = self.fails(self.check(self.empty()))
        self.assertEqual(out.count("not reviewed"), 3)

    def test_complete_record(self):
        """STC-009 to STC-011: open findings do not fail the check."""
        text = self.filled().replace('change = "added"\nstate = "reviewed"',
                                     'change = "added"\nstate = "skipped"\nreason = "generated"')
        text += FINDING.format("caller.py", "f([]) stops", "high", "open") + "line = 7\n"
        text += FINDING.format("app.py", "slow", "critical", "accepted") + 'reason = "rare"\n'
        text += '\n[[question]]\nfile = "app.py"\ntext = "Is ü allowed?"\n'
        text += BEHAVIOR.format("false")
        self.passes(text, "compared with: main\n", "files: 3 (2 reviewed, 1 skipped)",
                    "  skipped: new.py: generated\n", "findings: 1 open, 1 accepted\n",
                    "  open, high: caller.py:7: f([]) stops\n",
                    "  accepted, critical: app.py: slow (reason: rare)\n",
                    "questions: 1\n  app.py: Is ü allowed?\n",
                    "changed behavior: 1\n  not intended: app.py: sum -> average\n")

    def test_order_and_encoding_of_the_summary(self):
        """STC-011, STC-014: the most severe first, in UTF-8, one line each."""
        text = self.filled()
        for severity in ("info", "low", "critical", "medium", "high"):
            text += FINDING.format("app.py", f"a \\u001b {severity}", severity, "open")
        out = self.passes(text, "app.py: a \\x1b critical\n")
        found = [line.split(",")[1].split(":")[0].strip() for line in out.splitlines()
                 if line.startswith("  open,")]
        self.assertEqual(found, ["critical", "high", "medium", "low", "info"])
        out = self.passes(self.filled() + FINDING.format("app.py", "ä \u201c", "low", "open"),
                          env={"PYTHONIOENCODING": "ascii"})
        self.assertIn("app.py: ä \u201c\n", out)

    def test_unknown_state(self):
        """STC-008."""
        self.fails(self.check(self.filled().replace('state = "reviewed"', 'state = "done"', 1)),
                   "app.py: state is done")

    def test_damaged_commit(self):
        """STC-004: a tree that names a file twice stops the command."""
        blob = [git(self.repo, "hash-object", "-w", f).stdout.strip()
                for f in ("app.py", "caller.py")]
        raw = b"".join(b"100644 app.py\0" + bytes.fromhex(b) for b in blob)
        (self.tmp / "tree").write_bytes(raw)
        tree = git(self.repo, "hash-object", "-t", "tree", "--literally", "-w",
                   str(self.tmp / "tree")).stdout.strip()
        commit = git(self.repo, "commit-tree", "-p", "main", "-m", "x", tree).stdout.strip()
        git(self.repo, "update-ref", "HEAD", commit)
        self.fails(self.call(), "lists a file twice")

    def test_consumer_mode(self):
        """STC-001."""
        copy_data(self.repo / ".standards")
        self.tool = Path(shutil.copy2(self.tool, self.repo / ".standards/standards.py"))
        (self.repo / ".standards/lock.json").write_text("{}")
        self.assertEqual(len(self.files()), 3)

    # C2

    def test_gaps_in_one_run(self):
        """STC-008, STC-011: also together with a finding of a wrong form."""
        text = self.filled()
        app = text[text.index("[[file]]"):text.index("[[file]]\npath = \"new.py\"")]
        text = text.replace(app, "").replace('change = "added"', 'change = "deleted"')
        text = text.replace('change = "deleted"\nstate = "reviewed"\n\n',
                            'change = "deleted"\nstate = "skipped"\n\n', 1)
        old = text[text.index("[[file]]\npath = \"old.py\""):]
        text += "\n" + old + "\n" + app.replace("app.py", "caller.py")
        text += FINDING.format("app.py", " ", "high", "open")
        out = self.fails(self.check(text), "app.py: missing in the record",
                         "new.py: the file is added, not deleted",
                         "new.py: skipped without a reason", "old.py: listed twice",
                         "caller.py: not part of the change", "finding 1: case is empty")
        self.assertEqual(out.count("error:"), 6)

    def test_everything_skipped(self):
        """STC-008."""
        text = self.empty().replace('state = "open"\n', 'state = "skipped"\nreason = "x"\n')
        self.fails(self.check(text), "every file is skipped")
        self.fails(self.check(text.replace('reason = "x"\n', "")),
                   "every file is skipped", "app.py: skipped without a reason")

    def test_record_of_an_older_state(self):
        """STC-007; then a record of the rest (C3)."""
        text, before = self.filled(), git(self.repo, "rev-parse", "HEAD").stdout.strip()
        self.write("app.py", "three\n")
        commit_all(self.repo, "fix")
        self.fails(self.check(text), "the record is for", "make a new record")
        self.assertEqual(self.files(base=before), {"app.py": "modified"})
        self.fails(self.check(self.filled(), base=before), "the record is for")
        self.fails(self.check('base = ""\nhead = "x"\n'), "base is not a commit ID",
                   "head is not a commit ID")
        self.passes(self.filled(base=before), f"compared with: {before}", base=before)

    def test_findings_need_their_parts(self):
        """STC-006, STC-009, STC-010."""
        good = FINDING.format("app.py", "a case", "low", "open")
        for bad, message in (
                (FINDING.format("app.py", "c", "urgent", "open"), "severity is urgent"),
                (FINDING.format("app.py", "c", "low", "done"), "state is done"),
                (good.replace("app.py", "x/none.py"), "x/none.py is not a file"),
                ("\n[[question]]\nfile = \"none.py\"\ntext = \"t\"\n", "question 1: none.py"),
                (BEHAVIOR.format("true").replace("app.py", "none.py"), "behavior 1: none.py"),
                (good + "line = 0x" + "f" * 5000 + "\n", "line is missing or not"),
                (FINDING.format("app.py", "c", "low", "refuted"), "refuted without a reason"),
                (FINDING.format("app.py", "c", "low", "accepted"), "accepted without a reason"),
                (FINDING.format("none.py", "c", "low", "open"), "none.py is not a file"),
                (good.replace('case = "a case"\n', ""), "case is missing"),
                (good + "line = 0\n", "line is missing or not a number from 1"),
                (good + "line = true\n", "line is missing or not a number from 1"),
                (good + "place = 1\n", "unknown key place"),
                (BEHAVIOR.format('"yes"'), "intended is missing or not true or false"),
                ('\n[[question]]\nfile = "app.py"\n', "text is missing")):
            with self.subTest(message):
                self.fails(self.check(self.filled() + bad), message)
        self.passes(self.filled() + good)

    # C3

    def test_only_the_branch_counts(self):
        """STC-004: files that main got since are not part of the change."""
        git(self.repo, "switch", "-q", "main")
        self.write("other.py", "x\n")
        commit_all(self.repo, "other")
        git(self.repo, "switch", "-q", "work")
        self.assertNotIn("other.py", self.files())

    def test_rename_mode_link_and_submodule(self):
        """STC-004."""
        git(self.repo, "config", "diff.renames", "copies")
        git(self.repo, "config", "diff.ignoreSubmodules", "all")
        git(self.repo, "mv", "caller.py", "moved.py")
        (self.repo / "app.py").unlink()
        os.symlink("moved.py", self.repo / "app.py")
        head = git(self.repo, "rev-parse", "HEAD").stdout.strip()
        git(self.repo, "add", "-A")
        git(self.repo, "update-index", "--add", "--cacheinfo", f"160000,{head},sub")
        git(self.repo, "commit", "-qm", "more")
        self.assertEqual(self.files(), {
            "app.py": "type changed", "caller.py": "deleted", "moved.py": "added",
            "new.py": "added", "old.py": "deleted", "sub": "added"})
        self.write(".gitmodules",
                   '[submodule "sub"]\npath = sub\nurl = ./sub\nignore = all\n')
        now = git(self.repo, "rev-parse", "HEAD").stdout.strip()
        git(self.repo, "update-index", "--cacheinfo", f"160000,{now},sub")
        git(self.repo, "commit", "-qm", "moved")
        self.assertEqual(self.files(base=now), {"sub": "modified"})

    def index(self, entry):
        """An entry for a name that is not UTF-8, only in the index: macOS refuses such a file."""
        subprocess.run(["git", "-C", str(self.repo), "update-index", "--index-info"], check=True,
                       input=entry + b"\tbad\xff.py\n")

    def test_odd_names(self):
        """STC-005, STC-014."""
        for name in ('a "b" \\c.py', "ü.py", "line\nbreak.py", "bytes:x.py", "del\x7f.py",
                     "line\rbreak.py", "line\r\nbreak.py", "line\\nbreak.py",
                     "c1\x9b\u202e.py"):
            self.write(name, "x\n")
        git(self.repo, "add", "-A")
        self.index(b"100644 " + git(self.repo, "hash-object", "-w", "ü.py").stdout.strip().encode())
        git(self.repo, "commit", "-qm", "names")
        names = set(self.files())
        self.assertLess({'a "b" \\c.py', "ü.py", "line\nbreak.py", "bytes:bytes%3Ax.py",
                         "bytes:bad%FF.py", "del\x7f.py", "line\rbreak.py",
                         "line\r\nbreak.py", "line\\nbreak.py", "c1\x9b\u202e.py"}, names)
        self.assertEqual(len(names), 13)
        self.assertTrue(all(c.isprintable() or c == "\n" for c in self.empty()))
        self.assertEqual(self.empty(), self.empty(env={"PYTHONIOENCODING": "latin-1"}))
        self.passes(self.filled())
        out = self.passes(self.filled().replace(
            'break.py"\nchange = "added"\nstate = "reviewed"',
            'break.py"\nchange = "added"\nstate = "skipped"\nreason = "\\u001b[2J\\u202e"'))
        self.assertIn("  skipped: line\\nbreak.py: \\x1b[2J\\u202e\n", out)
        git(self.repo, "switch", "-q", "-c", "next")
        self.index(b"0 " + b"0" * 40)
        self.write("good.py", "x\n")
        commit_all(self.repo, "rename")
        self.assertEqual(self.files(base="work"),
                         {"bytes:bad%FF.py": "deleted", "good.py": "added"})

    def test_replaced_objects_do_not_count(self):
        """STC-004."""
        self.write("app.py", "three\n")
        commit_all(self.repo, "more")
        expected = self.files()
        self.assertEqual(len(expected), 3)
        git(self.repo, "tag", "-a", "-m", "v1", "v1", "main")
        git(self.repo, "tag", "-a", "-m", "v2", "v2", "HEAD~1")
        ids = [git(self.repo, "rev-parse", r).stdout.strip() for r in ("main", "HEAD~1")]
        git(self.repo, "replace", "HEAD", "main")
        git(self.repo, "replace", "v1", "v2")
        (self.repo / ".git/info/grafts").write_text(" ".join(ids) + "\n")
        for base in ("main", "v1"):
            self.assertEqual(self.files(base=base), expected)

    # C4

    def test_misuse(self):
        """STC-001."""
        for args in ((), ("--base", "main", "--base", "main"), ("--base", "main", "--all"),
                     ("--base", "main", "app.py"), ("--base",)):
            with self.subTest(args):
                r = run(self.tool, "change-review", *args, cwd=self.repo)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)

    def test_commits_that_do_not_fit(self):
        """STC-002, STC-003: the message goes to standard error."""
        git(self.repo, "config", "core.warnAmbiguousRefs", "false")
        git(self.repo, "update-ref", "refs/tags/HEAD", "main")   # newer git refuses this name
        self.assertEqual(len(self.files()), 3)
        git(self.repo, "tag", "-d", "HEAD")
        self.fails(self.call(base="^main"), "names no commit")
        git(self.repo, "tag", "main", "HEAD")
        git(self.repo, "switch", "-q", "--orphan", "alone")
        self.write("x", "x\n")
        git(self.repo, "add", "x")
        git(self.repo, "commit", "-qm", "alone")
        for base, message in (("nope", "nope names no commit"),
                              ("--all", "--all names no commit"),
                              ("main", "main has more than one meaning"),
                              ("main~0", "main~0 has more than one meaning"),
                              ("work", "no common commit"), ("HEAD", "changes no file")):
            with self.subTest(base):
                r = self.call(base=base)
                self.fails(r, message, "fix:")
                self.assertEqual(r.stdout, "")
        self.fails(self.call("--check", str(self.file), base="HEAD"), "changes no file")
        plain = self.tmp / "plain/scripts"
        plain.mkdir(parents=True)
        shutil.copy2(SCRIPTS / "standards.py", plain)
        self.fails(run(plain / "standards.py", "change-review", "--base", "main",
                       cwd=plain), "is not a git repository")

    def test_files_that_are_no_record(self):
        """STC-006."""
        self.fails(self.call("--check", str(self.tmp / "none")), "is not a file")
        self.fails(self.call("--check", "x" * 300), "is not a file")
        self.fails(self.call("--check", str(self.tmp)), "is not a file")
        self.fails(self.check("base = "), "is not valid TOML")
        self.file.write_bytes(b"a = '\xff'")
        self.fails(self.call("--check", str(self.file)), "is not valid TOML")
        with open(self.file, "wb") as f:
            f.truncate(50_000_001)
        self.fails(self.call("--check", str(self.file)), "is over 50000000 bytes")
        self.fails(self.check("other = 1\nfile = 2\n"), "unknown key other",
                   "base is not a commit ID", "file is not a list of tables")

    def test_wrong_form_does_not_hide_open_files(self):
        """STC-011."""
        text = self.empty().replace('"app.py"\nchange = "modified"\n', '"app.py"\n')
        out = self.fails(self.check('reviewer = "x"\n' + text), "unknown key reviewer",
                         "file 1: change is missing", "new.py: not reviewed",
                         "old.py: not reviewed")
        self.assertEqual(out.count("error:"), 4)

    def test_partial_clone_does_not_fetch(self):
        """STC-002, STC-012: a clone without the trees gets a message, no connection."""
        git(self.repo, "config", "uploadpack.allowFilter", "true")
        git(self.repo, "config", "uploadpack.allowAnySHA1InWant", "true")
        clone = self.tmp / "clone"
        git(self.tmp, "clone", "-q", "--no-checkout", "--filter=tree:0", "-b", "work",
            f"file://{self.repo}", str(clone))
        (clone / "scripts").mkdir()
        shutil.copy2(self.tool, clone / "scripts")
        r = run(clone / "scripts/standards.py", "change-review", "--base", "origin/main",
                cwd=clone, env={"GIT_ALLOW_PROTOCOL": "file"})
        self.fails(r, "does not hold all files")


if __name__ == "__main__":
    unittest.main()
