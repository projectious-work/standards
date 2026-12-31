# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Tests of scripts/docs-site.py: its judgment of built pages, and the version in the README.
Hugo is not needed; `scripts/docs-site.py check` tests the real site."""
import re, subprocess, sys, tempfile, unittest
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import SCRIPTS, commit_all, git

loader = SourceFileLoader("docs_site", str(SCRIPTS / "docs-site.py"))
ds = module_from_spec(spec_from_loader("docs_site", loader))
loader.exec_module(ds)

HEAD = '<title>a</title><meta http-equiv="Content-Security-Policy" content="default-src \'none\'">'


class FindingsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.site, self.root = Path(tmp.name, "site"), Path(tmp.name, "root")
        self.root.mkdir()
        (self.root / "LICENSE").touch()
        for name in ds.REQUIRED:
            path = self.site / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(HEAD + '<h2 id="one">1</h2>')

    def judge(self, html, name="docs/index.html"):
        (self.site / name).write_text(html)
        return ds.findings(self.site, self.root)

    def test_good_links(self):
        wrong, external, count = self.judge(
            HEAD + '<a href="getting-started/#one">a</a><a href="/standards/">b</a>'
            '<a href="https://example.com/x#y">c</a><a href="mailto:a@example.com">d</a>'
            f'<a href="{ds.REPOSITORY}/blob/main/LICENSE">e</a><a href="/brand/">f</a>')
        self.assertEqual((wrong, count), ([], 6))
        self.assertIn("https://example.com/x", external)

    def test_broken_links(self):
        for link, problem in (("nowhere/", "no such page"), ("getting-started/#two", "no such section"),
                              (f"{ds.REPOSITORY}/blob/main/NO.md", "no such file in this commit"),
                              (f"{ds.REPOSITORY}/blob/v0.0.1/LICENSE", "has no tag v0.0.1")):
            with self.subTest(link):
                wrong, _, _ = self.judge(HEAD + f'<a href="{link}">a</a>')
                self.assertEqual(len(wrong), 1, wrong)
                self.assertIn(problem, wrong[0])

    def test_a_page_without_policy_or_title_and_a_missing_page(self):
        (self.site / "404.html").unlink()
        text = "\n".join(self.judge("<p>a</p>")[0])
        for problem in ("404.html: missing", "docs/index.html: no content security policy",
                        "docs/index.html: no title"):
            self.assertIn(problem, text)


class ReleaseTest(unittest.TestCase):
    def test_the_newest_release(self):
        self.assertEqual(ds.newest_release("## [Unreleased]\n\n## [2.0.1] - 2026-01-02\n"
                                           "## [2.0.0] - 2026-01-01\n"), "v2.0.1")
        with self.assertRaises(ds.Failed):
            ds.newest_release("## [Unreleased]\n")

    def test_the_readme_names_the_newest_release(self):
        """DOC-081: the commands of the README install the current release."""
        version = ds.newest_release((ds.ROOT / "CHANGELOG.md").read_text("utf-8"))
        readme = (ds.ROOT / "README.md").read_text("utf-8")
        self.assertEqual(set(re.findall(r"\bv\d+\.\d+\.\d+\b", readme)), {version})


class CommitTest(unittest.TestCase):
    def test_the_commit_holds_the_site_and_leaves_the_checkout_alone(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo, site = Path(tmp, "repo"), Path(tmp, "site")
            site.mkdir()
            (site / "index.html").write_text("a")
            repo.mkdir()
            git(repo, "init", "-q", "-b", "main")
            (repo / "a.txt").write_text("a")
            commit_all(repo)
            old_root, old_run = ds.ROOT, ds.run

            def fake(*args, **options):   # Hugo is not installed everywhere
                return "hugo v1 x" if args[0] == "hugo" else old_run(*args, **{"cwd": repo, **options})
            ds.ROOT, ds.run = repo, fake
            self.addCleanup(lambda: (setattr(ds, "ROOT", old_root), setattr(ds, "run", old_run)))
            first = ds.commit_of(site, "a" * 40, "v1.0.0", None)
            self.assertIsNone(ds.commit_of(site, "a" * 40, "v1.0.0", first))
            shown = subprocess.run(["git", "show", "--stat", "--format=%B", first], cwd=repo,
                                   capture_output=True, text=True, check=True).stdout
            self.assertIn("Standards: v1.0.0", shown)
            self.assertIn("index.html", shown)
            self.assertNotIn("a.txt", shown)
            state = subprocess.run(["git", "status", "--porcelain"], cwd=repo, capture_output=True,
                                   text=True, check=True).stdout
            self.assertEqual(state, "")


if __name__ == "__main__":
    unittest.main()
