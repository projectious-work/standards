# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Tests of the layered settings and the command config (feature
specification standards-settings@v1), in a temporary repository."""
import contextlib, datetime, io, json, shutil, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import REPO, copy_repo, run, standards

TODAY = datetime.date(2026, 12, 24)
HEAD = 'schema = 1\n[repository]\nprofiles = ["cli", "service"]\n'
EXCEPTION = """[[repository.exceptions]]
rule = "BUD-005"
reason = "larger plan"
approved_by = "owner"
expires = "%s"
"""
SHOWN = {"agent-execution-budget.md", "software-supply-chain.md",
         "operations-and-deployment.md", "user-interface-design.md",
         "software-architecture-and-code-design.md", "git-branching-and-releases.md",
         "repository-documentation.md", "product-roadmap-and-development-evidence.md"}


class ConfigCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name) / "repo"
        self.repo.mkdir()
        self.bundle = Path(tmp.name) / "standards"
        shutil.copytree(REPO / "standards", self.bundle)
        self.defined = standards.lint_bundle(self.bundle)[1]

    def settings(self, text, head=HEAD):
        (self.repo / "standards.toml").write_text(head + text)

    def config(self, *args):
        """(exit status, stdout, stderr)"""
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                standards.cmd_config(self.repo, self.bundle, list(args), TODAY)
            except SystemExit as e:
                code = e.code
        return code, out.getvalue(), err.getvalue()

    def row(self, key):
        code, out, err = self.config(key, "--json")
        self.assertEqual(code, 0, out + err)
        row = json.loads(out)
        return row["value"], row["origin"], err

    def check(self):
        return standards.check_settings(self.repo, self.bundle, self.defined, set(), TODAY)

    def edit(self, *pairs):
        path = self.bundle / "settings.toml"
        text = path.read_text()
        for old, new in pairs:
            self.assertIn(old, text)
            text = text.replace(old, new, 1)
        path.write_text(text)

    def profile_defaults(self, defaults):
        self.edit(('stricter = "lower"\n', f'stricter = "lower"\nprofiles = {defaults}\n'))


class LayerTest(ConfigCase):
    KEY = "agents.parallel_agents"

    def test_company_default(self):
        self.settings("")
        self.assertEqual(self.row(self.KEY), (3, "company default", ""))

    def test_project_value(self):
        self.settings("[agents]\nparallel_agents = 1\n")
        self.assertEqual(self.row(self.KEY), (1, "standards.toml", ""))
        self.assertEqual(self.check(), [])

    def test_strictest_profile_wins_in_any_order(self):
        self.profile_defaults("{ cli = 1, service = 2, ui = 9 }")
        for names in ('"cli", "service"', '"service", "cli"'):
            self.settings("", f"schema = 1\n[repository]\nprofiles = [{names}]\n")
            self.assertEqual(self.row(self.KEY), (1, "profile cli", ""))

    def test_overlay_and_project_over_profile(self):
        self.profile_defaults("{ realtime = 2 }")
        head = 'schema = 1\n[repository]\nprofiles = ["cli"]\noverlays = ["realtime"]\n'
        self.settings("", head)
        self.assertEqual(self.row(self.KEY), (2, "profile realtime", ""))
        self.settings("[agents]\nparallel_agents = 1\n", head)
        self.assertEqual(self.row(self.KEY)[:2], (1, "standards.toml"))
        self.settings("[agents]\nparallel_agents = 3\n", head)
        self.assertEqual(self.row(self.KEY)[:2], (2, "profile realtime"))
        self.assertIn("3 is weaker than the profile realtime 2", self.check()[0])


class PolicyTest(ConfigCase):
    WEAK = "[agents]\nparallel_agents = 5\n"

    def test_weaker_value_does_not_apply(self):
        self.settings(self.WEAK)
        value, origin, err = self.row("agents.parallel_agents")
        self.assertEqual((value, origin), (3, "company default"))
        finding = ("standards.toml: agents.parallel_agents: 5 is weaker than the company "
                   "default 3; fix: use at most 3, or add a reviewed exception to "
                   "BUD-005 (PRF-040)")
        self.assertEqual(err, f"warning: {finding}\n")
        self.assertEqual(self.check(), [finding])

    def test_exception(self):
        self.settings(EXCEPTION % "2026-12-24" + self.WEAK)
        self.assertEqual(self.row("agents.parallel_agents"),
                         (5, "standards.toml, exception to BUD-005", ""))
        self.assertEqual(self.check(), [])
        self.settings(EXCEPTION % "2026-12-23" + self.WEAK)
        self.assertEqual(self.row("agents.parallel_agents")[0], 3)
        self.assertEqual(len(self.check()), 2)

    def test_exception_to_another_rule(self):
        self.settings(EXCEPTION.replace("BUD-005", "BUD-008") % "2027-01-01" + self.WEAK)
        self.assertEqual(self.row("agents.parallel_agents")[0], 3)

    def test_deadlines(self):
        self.settings("[security]\nfix_days = { critical = 3, low = 181 }\n")
        self.assertEqual(self.row("security.fix_days.critical")[0], 3)
        self.assertEqual(self.row("security.fix_days.high")[0], 30)
        self.assertEqual(self.row("security.fix_days.low")[0], 180)
        self.assertEqual(len(self.check()), 1)

    def test_free_setting_and_schema_limit(self):
        self.settings("[design]\ntouch_target = 24\n")
        self.assertEqual(self.row("design.touch_target"), (24, "standards.toml", ""))
        self.assertEqual(self.check(), [])
        self.settings("[design]\ntouch_target = 23\n")
        self.assertIn("23 is below 24", self.check()[0])


class CommandTest(ConfigCase):
    def test_list(self):
        self.settings('[approval]\nmode = "owner"\n')
        code, out, err = self.config()
        entries = standards.load_setting_list(self.bundle)
        self.assertEqual((code, err, len(out.splitlines())), (0, "", len(entries)))
        self.assertIn("agents.review_rounds = 2\n", out)
        self.assertIn('approval.mode = "owner"\n', out)
        rows = json.loads(self.config("--json")[1])
        self.assertEqual([r["key"] for r in rows], [e["key"] for e in entries])
        self.assertEqual(set(rows[0]), {"key", "value", "origin", "company_default", "rule",
                                        "policy", "stricter", "title"})

    def test_one_value(self):
        self.settings("")
        self.assertEqual(self.config("agents.review_rounds"), (0, "2\n", ""))
        self.assertEqual(self.config("approval.mode"), (0, "owner\n", ""))

    def test_control_characters_and_no_file_written(self):
        self.settings('[tickets]\nsystem = "a\\u001b[1m\\nb"\n')
        before = sorted(self.repo.rglob("*"))
        self.assertEqual(self.config("tickets.system")[1], "a\\x1b[1m\\nb\n")
        self.assertIn('tickets.system = "a\\u001b[1m\\nb"\n', self.config()[1])
        self.assertEqual(sorted(self.repo.rglob("*")), before)

    def test_explain(self):
        self.settings("[agents]\nreview_rounds = 1\n")
        self.assertEqual(self.config("agents.review_rounds", "--explain")[1],
                         "agents.review_rounds = 1\n"
                         "  Rounds of an independent review gate, at most\n"
                         "  from: standards.toml; company default: 2\n"
                         "  rule: BUD-008; policy: stricter-only, lower is stricter\n")

    def test_errors(self):
        self.settings("")
        self.assertEqual(self.config("--json", "--explain"), self.config("--json"))
        code, out, _ = self.config("agents.rounds")
        self.assertEqual(code, 1)
        self.assertIn("error: config: unknown setting agents.rounds; fix: ", out)
        for args in (("--all",), ("a.b", "c.d"), ("--json", "--json")):
            code, _, err = self.config(*args)
            self.assertEqual(code, 2)
            self.assertIn("error: config: unexpected arguments", err)
        for text in ("broken [", "[agents]\nparallel_agents = 0\n",
                     '[agents]\nparallel_agents = "2"\n'):
            self.settings(text)
            code, out, _ = self.config("agents.review_rounds")
            self.assertEqual(code, 1)
            self.assertTrue(out.startswith("error: standards.toml: "), out)

    def test_missing_files(self):
        code, out, err = self.config("agents.review_rounds")
        self.assertEqual((code, out), (0, "2\n"))
        self.assertIn("warning: standards.toml: missing, the defaults apply", err)
        (self.bundle / "settings.toml").write_text("broken [")
        code, out, _ = self.config()
        self.assertEqual(code, 1)
        self.assertIn("error: settings.toml: (top level): not valid TOML", out)
        (self.bundle / "settings.toml").unlink()
        code, out, _ = self.config()
        self.assertEqual(code, 1)
        self.assertIn("this bundle has no settings.toml", out)
        self.assertEqual(standards.lint_setting_data(self.bundle, set(), set()), [])


class ListLintTest(ConfigCase):
    def lint(self):
        return standards.lint_setting_data(self.bundle, self.defined, SHOWN)

    def test_shipped_list(self):
        self.assertEqual(self.lint(), [])

    def test_standard_outside_every_skill(self):
        found = standards.lint_setting_data(self.bundle, self.defined,
                                            SHOWN - {"agent-execution-budget.md"})
        self.assertEqual(len(found), 3, found)

    def test_new_bundle_has_no_list(self):
        source = copy_repo(self.repo.parent / "source")
        new = self.repo.parent / "new"
        tool = new / "scripts/standards.py"
        r = run(source / "scripts/standards.py", "new-bundle", str(new), "--name", "demo",
                "--owner", "Demo", cwd=source)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        r = run(tool, "config", cwd=new)
        self.assertEqual(r.returncode, 1)
        self.assertIn("this bundle has no settings.toml", r.stdout)

    def test_findings(self):
        first = 'key = "agents.parallel_agents"'
        path = self.bundle / "settings.toml"
        original = path.read_text()
        for pair, cause in (
                (("schema = 1", "schema = ["), "not valid TOML"),
                (("default = 3", ""), "missing required key 'default'"),
                ((first, 'key = "agents.rounds"'), "not a key of"),
                ((first, 'key = "agents.review_rounds"'), "listed twice"),
                (("default = 3", "default = 0"), "0 is below 1"),
                (('default = "minimal"', 'default = "none"'), "differs from 'minimal'"),
                (("BUD-005", "BUD-999"), "BUD-999 is not a rule of"),
                (("BUD-005", "SSC-028"), "SSC-028 is not a rule of"),
                (('stricter = "lower"\n', ""), "no order"),
                (('stricter = "lower"\n', 'stricter = "lower"\nprofiles = { web = 2 }\n'),
                 "unknown profile web"),
                (('default = "en"\n', 'default = "en"\nstricter = "lower"\n'),
                 "stricter needs whole numbers"),
                (('default = "en"\n',
                  'default = "en"\nprofiles = { cli = "de", ui = "fr" }\n'), "no order")):
            with self.subTest(cause=cause, pair=pair):
                path.write_text(original)
                self.edit(pair)
                found = self.lint()
                self.assertEqual(len(found), 1, found)
                self.assertTrue(found[0].startswith("settings.toml: "), found)
                self.assertIn(cause, found[0])
                self.assertIn("; fix: ", found[0])


class ViewTest(ConfigCase):
    def notes(self, text):
        self.settings(text)
        return standards.setting_notes(self.repo, self.bundle)

    def test_only_numbers_that_differ(self):
        self.assertEqual(self.notes('[approval]\nmode = "second-person"\n'
                                    'approvers = ["a"]\n[agents]\nreview_rounds = 2\n'), {})
        self.assertEqual(self.notes("[agents]\nreview_rounds = 1\nparallel_agents = 2\n"),
                         {"agent-execution-budget.md": "Values in force in this repository: "
                          "`agents.parallel_agents` = 2 (`BUD-005`), "
                          "`agents.review_rounds` = 1 (`BUD-008`)."})

    def test_no_clock_and_no_unapproved_value(self):
        weak = "[agents]\nparallel_agents = 5\n"
        self.assertEqual(self.notes(weak), {})
        self.assertEqual(self.notes(EXCEPTION % "2020-01-01" + weak),
                         {"agent-execution-budget.md": "Values in force in this repository: "
                          "`agents.parallel_agents` = 5 (`BUD-005`, exception until "
                          "2020-01-01, then 3)."})
        self.assertEqual(self.notes("broken ["), {})
        self.assertEqual(self.notes("[agents]\nparallel_agents = 0\n"), {})

    def test_commands_in_both_modes(self):
        source = copy_repo(self.repo.parent / "source")
        target = self.repo.parent / "consumer"
        target.mkdir()
        (target / "standards.toml").write_text(HEAD + "[agents]\nreview_rounds = 1\n")
        tool = source / "scripts/standards.py"
        r = run(tool, "install", str(target), "--allow-unreleased", cwd=source)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        settings = source / "standards.toml"
        settings.write_text(settings.read_text().replace(
            "[agents]\n", "[agents]\nreview_rounds = 1\n"))
        for root, script, fresh, check in (
                (target, target / ".standards/standards.py", True, ["check"]),
                (source, tool, False, ["sync", "--check"])):
            with self.subTest(root=root.name):
                if not fresh:
                    r = run(script, *check, cwd=root)
                    self.assertIn("stale: AGENTS.md", r.stdout)
                    run(script, "sync", cwd=root)
                r = run(script, *check, cwd=root)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertIn("`agents.review_rounds` = 1", (root / "AGENTS.md").read_text())
                r = run(script, "config", "agents.review_rounds", cwd=root)
                self.assertEqual((r.returncode, r.stdout), (0, "1\n"), r.stderr)


if __name__ == "__main__":
    unittest.main()
