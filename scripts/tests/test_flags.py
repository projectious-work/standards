# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Tests of the feature flag registry (feature specification
standards-flags@v1), in a temporary repository."""
import datetime, sys, tempfile, tomllib, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import REPO, standards

BUNDLE = REPO / "standards"
SPEC = tomllib.loads((REPO / "docs/specs/standards-flags/v1/interfaces.toml").read_text())
EXAMPLE = SPEC["format"][0]["example"]
TODAY = datetime.date(2026, 12, 20)
DATE = 'remove-by = "2027-02-01"'
OPERATIONAL = 'created = "2026-11-02"\ndefault = "on"'


class FlagRegistryTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name) / "repo"
        self.repo.mkdir()
        self.file = self.repo / "flags.toml"

    def check(self, text=None):
        if text is not None:
            self.file.write_text(text)
        problems, warnings = [], []
        standards.check_flags(self.repo, BUNDLE, problems, warnings, TODAY)
        return problems, warnings

    def change(self, *pairs):
        text = EXAMPLE
        for old, new in pairs:
            self.assertIn(old, text)
            text = text.replace(old, new, 1)
        return self.check(text)

    def message(self, ident, **values):
        """The text of the interface catalog with its variables filled in."""
        text = next(m["text"] for m in SPEC["message"] if m["id"] == ident)
        for k, v in values.items():
            text = text.replace(f"<{k}>", v)
        return "flags.toml: " + text

    def assertSchema(self, result, *parts):
        problems, warnings = result
        self.assertEqual((len(problems), warnings), (1, []), result)
        for part in ("flags.toml: ", "; fix: ", "(ARC-039)", *parts):
            self.assertIn(part, problems[0])

    def test_stf_001_003_quiet(self):
        self.assertEqual(self.check(), ([], []))
        for text in (EXAMPLE, "", "schema = 1\n", EXAMPLE.replace("schema = 1", "")):
            self.assertEqual(self.check(text), ([], []), text)

    def test_stf_002_not_a_file(self):
        want = ([self.message("registry.not-file")], [])
        self.file.mkdir()
        self.assertEqual(self.check(), want)
        self.file.rmdir()
        self.file.symlink_to("absent.toml")
        self.assertEqual(self.check(), want)

    def test_stf_002_symlinks(self):
        outside = self.repo.parent / "secret.toml"
        outside.write_text("secret [")
        self.file.symlink_to(outside)
        self.assertEqual(self.check(), ([self.message("registry.outside")], []))
        self.file.unlink()
        (self.repo / "real.toml").write_text(EXAMPLE)
        self.file.symlink_to("real.toml")
        self.assertEqual(self.check(), ([], []))

    def test_stf_003_syntax(self):
        self.assertSchema(self.check("broken ["), "not valid TOML (")
        self.file.write_bytes(b"\xff\xfe")
        self.assertSchema(self.check(), "not valid TOML (")

    def test_stf_003_schema(self):
        for old, new, part in (
                ('owner = "payments team"\n', "", "owner"),
                ('"release"', '"beta"', "kind"),
                ('"2026-11-02"', "2026-11-02", "quote it"),
                (DATE, 'remove-by = "soon"', "remove-by"),
                (DATE, 'remove-by = "2027-02-30"', "remove-by"),
                ('"payments team"', r'"a\u001b[2Jb"', "owner"),
                ('"payments team"', '""', "owner"),
                ('"new-checkout"', r'"a\nb"', "name"),
                (DATE, DATE + '\ndefault = "maybe"', "default"),
                ("schema = 1", "schema = 2", "schema")):
            with self.subTest(new=new):
                result = self.change((old, new))
                self.assertSchema(result, part)
                self.assertNotIn("\x1b", result[0][0])

    def test_stf_004_unknown_keys(self):
        self.assertEqual(self.change((DATE, DATE + '\nticket = "#12"')), ([], []))
        self.assertSchema(self.check('[[flags]]\nname = "a"\n'), "flags")

    def test_stf_005_twice(self):
        entry = EXAMPLE[EXAMPLE.index("[[flag]]"):EXAMPLE.rindex("[[flag]]")]
        want = ([self.message("flag.twice", name="new-checkout")], [])
        self.assertEqual(self.check(EXAMPLE + entry), want)
        self.assertEqual(self.check(EXAMPLE + entry + entry), want)

    def test_stf_006_007_release_and_experiment(self):
        for kind in ("release", "experiment"):
            swap = ('"release"', f'"{kind}"')
            self.assertEqual(self.change(swap, (DATE, "")), (
                [self.message("flag.no-date", name="new-checkout", kind=kind)], []))
            self.assertEqual(self.change(swap, (DATE, DATE + '\ndefault = "on"')), (
                [self.message("flag.default-on", name="new-checkout", kind=kind)], []))
            self.assertEqual(self.change(swap, (DATE, DATE + '\ndefault = "off"')),
                             ([], []))

    def test_stf_008_operational_default(self):
        self.assertEqual(self.change(('default = "on"', "")), (
            [], [self.message("flag.no-default", name="fraud-check")]))
        self.assertEqual(self.change(('default = "on"', 'default = "off"')), ([], []))

    def overdue(self, name, days, date):
        return self.message("flag.overdue", name=name, n=days, date=date,
                            owner="payments team")

    def test_stf_009_011_dates(self):
        self.assertEqual(self.change((DATE, 'remove-by = "2026-12-19"')), (
            [], [self.overdue("new-checkout", "1", "2026-12-19")]))
        for date in ("2026-12-20", "2099-01-01"):
            self.assertEqual(self.change((DATE, f'remove-by = "{date}"')), ([], []))
        self.assertEqual(
            self.change((OPERATIONAL, OPERATIONAL + '\nremove-by = "2026-12-01"')),
            ([], [self.overdue("fraud-check", "19", "2026-12-01")]))

    def test_stf_012_errors_do_not_hide_warnings(self):
        self.assertEqual(
            self.change((DATE, ""),
                        (OPERATIONAL, OPERATIONAL + '\nremove-by = "2026-12-01"')),
            ([self.message("flag.no-date", name="new-checkout", kind="release")],
             [self.overdue("fraud-check", "19", "2026-12-01")]))

    def test_stf_013_to_015_text(self):
        text = (BUNDLE / "software-architecture-and-code-design.md").read_text()
        self.assertIn(EXAMPLE.strip(), text)
        for part in ("**ARC-079**", "`flags.toml`", "reads only the registry"):
            self.assertIn(part, text)


if __name__ == "__main__":
    unittest.main()
