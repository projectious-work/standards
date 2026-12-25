# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Tests of the command impact (feature specification standards-rule-impact@v1),
in a temporary repository with a small bundle."""
import json, os, re, subprocess, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import copy_repo, run, standards

OLD, NEW = "docs/specs/demo/v1/requirements.md", "docs/specs/demo/v2/requirements.md"


class CitationTest(unittest.TestCase):
    def cites(self, text, rule="ABC-005"):
        return bool(standards.positions(text, rule))

    def test_whole_ids_and_ranges(self):
        for text in ("`ABC-005`", "see ABC-005.", "`ABC-001` to `ABC-009`",
                     "`ABC-001` to\n  `ABC-009`", "ABC-001\u2013ABC-009",
                     "`ABC-005` to `ABC-009`", "`ABC-001` to `ABC-005`"):
            self.assertTrue(self.cites(text), text)
        for text in ("ABC-0051", "XABC-005", "LNG-ABC-005", "`ABC-001` to `ABC-004`",
                     "`ABC-006` to `ABC-009`", "`ABD-001` to `ABD-009`",
                     "`ABC-001` and `ABC-009`"):
            self.assertFalse(self.cites(text), text)

    def test_citing_rule_ends_at_the_next_rule_or_heading(self):
        text = ("- **ABC-001** One.\n  More `X`.\n- **ABC-002** Two.\n\n"
                "```text\n**ABC-003**\n```\nTail.\n\n## Next\n\nFree.\n")
        defined = standards.definitions(text)
        self.assertEqual([r for _, r in defined], ["ABC-001", "ABC-002"])
        for word, rule in (("More", "ABC-001"), ("Two", "ABC-002"), ("Tail", "ABC-002"),
                           ("Free", None)):
            self.assertEqual(standards.citing_rule(text, defined, text.index(word)), rule)


class ImpactTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.repo = copy_repo(Path(cls.tmp.name) / "repo")
        files = {"notes.md": "one\nsee `AUS-014`\n", "ignored.md": "`AUS-014`\n",
                 ".git/info/exclude": "ignored.md\n", OLD: "`AUS-014`\n",
                 NEW: "\n\n`AUS-014`\n"}
        for name, text in files.items():
            path = cls.repo / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        (cls.repo / "data.bin").write_bytes(b"\0AUS-014\xff")
        os.symlink("notes.md", cls.repo / "link.md")

    def impact(self, *args):
        return run(self.repo / "scripts/standards.py", "impact", *args, cwd=self.repo)

    def data(self, rule):
        r = self.impact(rule, "--json")
        self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout)
        return json.loads(r.stdout)

    def test_groups(self):
        """STI-005 to STI-010."""
        d = self.data("AUS-014")
        self.assertEqual((d["file"], d["retired"], d["always_on"]),
                         ("standards/agent-use.md", False, False))
        line = (self.repo / d["file"]).read_text().splitlines()[d["line"] - 1]
        self.assertIn("**AUS-014**", line)
        self.assertLessEqual({"s-agent-use", "s-pause", "s-resume", "s-learn"},
                             set(d["skills"]))
        files = {(f["file"], f["line"]) for f in d["files"]}
        self.assertIn(("notes.md", 2), files)
        names = {f for f, _ in files}
        self.assertFalse(names & {"ignored.md", "link.md", "data.bin"}, names)
        self.assertFalse([n for n in names if "/skills/" in n], names)
        self.assertIn({"file": NEW, "line": 3}, d["specifications"])
        self.assertNotIn(OLD, [s["file"] for s in d["specifications"]])
        self.assertGreaterEqual(d["older_specifications"], 1)
        self.assertGreater(d["searched"], 100)

    def test_citing_rules_and_other_text(self):
        """STI-006, STI-007: each rule once; tables outside rules by line."""
        d = self.data("ABL-015")
        rules = [r["rule"] for r in d["rules"]]
        self.assertIn("SDC-026", rules)
        self.assertEqual(len(rules), len(set(rules)))
        self.assertNotIn("ABL-015", rules)
        self.assertIn("standards/iso-27001-control-mapping.md",
                      [s["file"] for s in d["standards"]])
        for entry in d["rules"] + d["standards"]:
            text = (self.repo / entry["file"]).read_text().splitlines()
            self.assertRegex(text[entry["line"] - 1], r"ABL-\d{3}")

    def test_always_on_block_is_not_a_file(self):
        self.assertTrue(self.data("BUD-008")["always_on"])
        self.assertNotIn("AGENTS.md", [f["file"] for f in self.data("COM-024")["files"]])

    def test_text_output_holds_the_same_facts(self):
        """STI-001."""
        d, r = self.data("AUS-014"), self.impact("AUS-014")
        self.assertEqual(r.returncode, 0)
        self.assertTrue(r.stdout.startswith(f"AUS-014: {d['file']}:{d['line']}\n"))
        self.assertIn("  notes.md:2\n", r.stdout)
        places = sum(len(d[k]) for k in ("rules", "standards", "specifications", "files"))
        self.assertEqual(len(re.findall(r"^  ", r.stdout, re.M)), places)
        self.assertIn(f"files searched: {d['searched']}\n", r.stdout)

    def test_retired_rule(self):
        d = self.data("BUD-013")
        self.assertTrue(d["retired"])
        line = (self.repo / d["file"]).read_text().splitlines()[d["line"] - 1]
        self.assertIn("BUD-013: retired in", line)
        self.assertIn("BUD-013: retired, ", self.impact("BUD-013").stdout)

    def test_errors(self):
        """STI-002, STI-003."""
        r = self.impact("AUS-999")
        self.assertEqual(r.returncode, 1)
        self.assertIn("unknown rule ID AUS-999", r.stdout)
        for args in ((), ("AUS-014", "AUS-015"), ("AUS-014", "--all"),
                     ("AUS-014", "--json", "--json")):
            self.assertEqual(self.impact(*args).returncode, 2, args)

    def test_repeatable_and_read_only(self):
        """STI-001, STI-011."""
        status = ["git", "status", "--porcelain"]
        before = subprocess.run(status, cwd=self.repo, capture_output=True).stdout
        self.assertEqual(self.impact("AUS-014").stdout, self.impact("AUS-014").stdout)
        self.assertEqual(subprocess.run(status, cwd=self.repo, capture_output=True).stdout,
                         before)

    def test_consumer_mode(self):
        """STI-001 in a consumer repository."""
        source = copy_repo(Path(self.tmp.name) / "source")
        target = Path(self.tmp.name) / "app"
        target.mkdir()
        subprocess.run(["git", "init", "-q", str(target)], check=True)
        r = run(source / "scripts/standards.py", "install", str(target),
                "--allow-unreleased", cwd=source)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        (target / "own.md").write_text("`AUS-014`\n")
        r = run(target / ".standards/standards.py", "impact", "AUS-014", "--json", cwd=target)
        d = json.loads(r.stdout)
        self.assertEqual(d["file"], ".standards/agent-use.md")
        self.assertEqual(d["files"], [{"file": "own.md", "line": 1}])
        r = run(target / ".standards/standards.py", "spec-page", "shop@v1", cwd=target)
        self.assertEqual((r.returncode, r.stdout), (1, "error: spec-page: shop@v1 does not "
                         "exist; fix: name a version in docs/specs/\n"))

    def test_outside_a_git_repository(self):
        """STI-012."""
        plain = copy_repo(Path(self.tmp.name) / "plain", with_git=False)
        r = run(plain / "scripts/standards.py", "impact", "AUS-014", cwd=plain)
        self.assertEqual(r.returncode, 1)
        self.assertIn("is not a git repository; fix:", r.stderr)


if __name__ == "__main__":
    unittest.main()
