# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Tests of the modularization levels and the module map (feature
specification standards-modularity@v1), in a temporary repository."""
import os, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import REPO, standards

BUNDLE = REPO / "standards"
MAP = '''schema = 1
boundary_check = "touch ran"

[[module]]
id = "billing"
path = "src/billing"
owns = "How an order becomes an invoice"
api = ["src/billing/api.py"]
uses = ["foundation"]

[[module]]
id = "billing/tax"
path = "src/billing/tax"
owns = "Tax rules per country"
api = ["src/billing/tax/api.py"]
uses = ["foundation"]

[[module]]
id = "foundation"
path = "src/foundation"
owns = "Money and dates"
api = ["src/foundation/api.py"]
'''


class ModuleMapTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name) / "repo"
        for d in ("billing/tax", "foundation", "uncovered"):
            (self.repo / "src" / d).mkdir(parents=True)
            (self.repo / "src" / d / "api.py").write_text("")
        (self.repo / "src/billing/api.py").write_text("")
        self.level("advanced")

    def level(self, value):
        table = f'[architecture]\nmodularization = "{value}"\n' if value else ""
        (self.repo / "standards.toml").write_text(
            'schema = 1\n[repository]\nprofiles = ["library"]\n' + table)

    def check(self, text=MAP):
        if text is not None:
            (self.repo / "modules.toml").write_text(text)
        problems = []
        standards.check_modules(self.repo, BUNDLE, problems)
        return problems

    def change(self, *pairs):
        text = MAP
        for old, new in pairs:
            self.assertIn(old, text)
            text = text.replace(old, new, 1)
        return self.check(text)

    def uses(self, name, *used):
        """The map with the uses of one module replaced."""
        blocks = MAP.split("[[module]]")
        for i, b in enumerate(blocks):
            if f'id = "{name}"\n' in b:
                kept = "\n".join(l for l in b.splitlines() if not l.startswith("uses"))
                blocks[i] = f"{kept.rstrip()}\nuses = {list(used)}\n\n"
        return self.check("[[module]]".join(blocks).replace("'", '"'))

    def assertOne(self, problems, *parts):
        self.assertEqual(len(problems), 1, problems)
        self.assertTrue(problems[0].startswith("modules.toml: "), problems)
        for part in ("; fix: ", *parts):
            self.assertIn(part, problems[0])

    def test_stm_001_setting(self):
        for value, count in (("none", 0), ("minimal", 0), ("advanced", 0),
                             (None, 0), ("strict", 1)):
            self.level(value)
            found = standards.check_settings(self.repo, BUNDLE, {}, {})
            self.assertEqual(len(found), count, found)
        self.assertIn("architecture.modularization", found[0])

    def test_stm_002_other_levels_ignore_the_map(self):
        for value in (None, "none", "minimal"):
            self.level(value)
            self.assertEqual(self.check("broken ["), [])

    def test_stm_003_missing(self):
        self.assertOne(self.check(None), "missing, but architecture.modularization")

    def test_stm_004_valid_and_schema(self):
        self.assertEqual(self.check(), [])
        self.assertOne(self.check("broken ["), "not valid TOML")
        self.assertOne(self.change(('owns = "Money and dates"\n', "")), "owns")
        self.assertOne(self.change(('owns = "Money', 'size = 3\nowns = "Money')), "size")
        self.assertOne(self.change(('path = "src/foundation"', 'path = "../x"')), "path")
        self.assertOne(self.change(('boundary_check = "touch ran"\n', "")),
                       "boundary_check")
        (self.repo / "modules.toml").write_bytes(b"\xff\xfe")
        self.assertOne(self.check(None), "UTF-8")

    def test_stm_005_006_ids_and_parents(self):
        double = MAP[MAP.index('[[module]]\nid = "foundation"'):]
        self.assertOne(self.check(MAP + "\n" + double), "foundation: declared twice")
        self.assertOne(self.change(('id = "billing"', 'id = "sales"')),
                       "billing/tax: parent billing is not declared")

    def test_stm_007_008_paths(self):
        self.assertOne(self.change(('path = "src/foundation"', 'path = "src/none"')),
                       "path src/none does not exist")
        outside = self.repo.parent / "outside"
        outside.mkdir()
        os.symlink(outside, self.repo / "src/link")
        self.assertOne(self.change(('path = "src/foundation"', 'path = "src/link"')),
                       "path src/link resolves outside the repository")
        (self.repo / "src/tax").mkdir()
        (self.repo / "src/tax/api.py").write_text("")
        self.assertOne(self.change(('path = "src/billing/tax"', 'path = "src/tax"'),
                                   ('"src/billing/tax/api.py"', '"src/tax/api.py"')),
                       "billing/tax: path src/tax is not below the path of billing")
        self.assertOne(self.change(('path = "src/foundation"', 'path = "src"')),
                       "foundation: path src overlaps the path of billing")

    def test_stm_009_api(self):
        self.assertOne(self.change(('"src/foundation/api.py"', '"src/foundation/no.py"')),
                       "api src/foundation/no.py does not exist")
        self.assertOne(self.change(('"src/foundation/api.py"', '"src/billing/api.py"')),
                       "api src/billing/api.py is not in the module's path")

    def test_stm_010_visibility(self):
        self.assertEqual(self.uses("billing/tax", "foundation"), [])
        self.assertOne(self.uses("billing", "nothing"), "uses nothing, which is not declared")
        self.assertOne(self.uses("billing/tax", "billing"), "in its own tree")
        self.assertOne(self.uses("billing", "billing/tax"), "in its own tree")
        self.assertOne(self.uses("billing", "billing"), "in its own tree")
        self.assertOne(self.uses("foundation", "billing/tax"),
                       "uses billing/tax, which is private", "public API of billing (")

    def test_stm_011_cycles(self):
        ring = "cycle: billing -> foundation -> billing;"
        self.assertOne(self.uses("foundation", "billing"), ring)
        text = MAP.replace('uses = ["foundation"]\n', "", 1)   # only billing/tax uses it
        self.assertOne(self.check(text + 'uses = ["billing"]\n'), ring)
        (self.repo / "src/third").mkdir()
        (self.repo / "src/third/api.py").write_text("")
        third = '\n[[module]]\nid = "third"\npath = "src/third"\nowns = "x"\n' \
            'api = ["src/third/api.py"]\nuses = ["billing"]\n'
        self.assertOne(self.check(MAP + 'uses = ["third"]\n' + third),
                       "cycle: billing -> foundation -> third -> billing;")

    def test_stm_012_013_uncovered_files_and_no_execution(self):
        self.assertEqual(self.check(), [])
        self.assertFalse((self.repo / "ran").exists() or Path("ran").exists())

    def test_stm_014_017_texts(self):
        text = (BUNDLE / "software-architecture-and-code-design.md").read_text()
        for rule in range(72, 79):
            self.assertIn(f"**ARC-0{rule}**", text)
        self.assertIn("`[architecture]`",
                      (BUNDLE / "application-profiles.md").read_text())
        self.assertTrue((REPO / "docs/guides/modularization-trial.md").is_file())

    def test_stm_016_this_repository(self):
        problems = []
        standards.check_modules(REPO, BUNDLE, problems)
        self.assertEqual(problems, [])
        self.assertEqual(standards.modularization_level(REPO), "advanced")


if __name__ == "__main__":
    unittest.main()
