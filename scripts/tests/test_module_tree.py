# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Tests of scripts/build-standards.py: the built file is current, and each
rule of the module tree has a finding."""
import contextlib, importlib.util, io, shutil, tempfile, unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
REPO = SCRIPTS.parent
_spec = importlib.util.spec_from_file_location("build_standards",
                                               SCRIPTS / "build-standards.py")
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class ModuleTreeTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.tree = self.root / tool.TREE
        shutil.copytree(REPO / tool.TREE, self.tree,
                        ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy2(REPO / tool.MAP, self.root / tool.MAP)

    def edit(self, name, old, new):
        p = self.tree / name
        text = p.read_text(encoding="utf-8")
        self.assertIn(old, text)
        p.write_text(text.replace(old, new, 1), encoding="utf-8")

    def assertFinding(self, text):
        errors = []
        self.assertIsNone(tool.build(self.root, errors))
        self.assertTrue(any(text in e and "; fix: " in e for e in errors), errors)

    def test_built_file_is_current_and_build_is_deterministic(self):
        errors = []
        text = tool.build(REPO, errors)
        self.assertEqual(errors, [])
        self.assertEqual(text, (REPO / tool.OUTPUT).read_text(encoding="utf-8"))
        self.assertEqual(text, tool.build(self.root, errors))

    def test_check_reports_how_many_modules_it_checked(self):
        """VER-045"""
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(tool.main(["--check"]), 0)
        count = len(list((REPO / tool.TREE).rglob("*.py")))
        self.assertGreater(count, 0)
        self.assertEqual(out.getvalue(), f"module tree: ok ({count} modules checked)\n")

    def test_import_past_the_public_api(self):
        self.edit("views/render.py", "from ..bundle import",
                  "from ..bundle.sources import")
        self.assertFinding("import of ..bundle.sources")

    def test_name_outside_the_public_api(self):
        self.edit("main.py", "from .commands import ", "from .commands import cmd_install, ")
        self.assertFinding("cmd_install is not in the public API of commands")

    def test_cycle_between_packages(self):
        self.edit("bundle/lock.py", "from ..foundation import",
                  "from ..views import link_dest\nfrom ..foundation import")
        self.edit("bundle/lock.py", "def bundle_files(", "X = link_dest\n\n\ndef bundle_files(")
        self.assertFinding("packages import each other in a cycle")

    def test_cycle_between_modules(self):
        self.edit("foundation/files.py", "import hashlib",
                  "from .git import git\nimport hashlib")
        self.edit("foundation/files.py", "def read(", "X = git\n\n\ndef read(")
        self.edit("foundation/git.py", "GIT_TIMEOUT = ",
                  "from .files import read\nY = read\nGIT_TIMEOUT = ")
        self.assertFinding("modules import each other in a cycle")

    def test_map_differs_from_imports(self):
        """STM-016"""
        p = self.root / tool.MAP
        text = p.read_text()
        p.write_text(text.replace('uses = ["formats", "foundation"]',
                                  'uses = ["foundation"]', 1))
        self.assertFinding("declares uses ['foundation'] but imports")

    def test_duplicate_name(self):
        self.edit("lint/links.py", "LINK = ", "FENCE = 1\nLINK = ")
        self.assertFinding("FENCE is also defined in")

    def test_missing_and_unused_import(self):
        self.edit("lint/links.py", "import rel, standard_files", "import rel")
        self.assertFinding("standard_files is used but not imported")
        self.edit("lint/links.py", "import rel", "import rel, standard_files, DiskSrc")
        self.assertFinding("DiskSrc is imported but not used")

    def test_unreachable_module(self):
        (self.tree / "lint/spare.py").write_text('"""Spare."""\nSPARE = 1\n')
        self.assertFinding("not reachable from main.py")


if __name__ == "__main__":
    unittest.main()
