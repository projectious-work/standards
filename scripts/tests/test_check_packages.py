# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Tests of scripts/check-packages.py without a network: the registries are replaced."""
import contextlib, hashlib, importlib.util, io, json, shutil, tarfile, tempfile, unittest, zipfile
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent.parent.parent
spec = importlib.util.spec_from_file_location("check_packages", REPO / "scripts/check-packages.py")
cp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cp)

BSD = ("Redistribution and use in source and binary forms, with or without modification. "
       "Neither the name of the holder")


def packed(files):
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode="w:gz") as archive:
        for name, text in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(text.encode())
            archive.addfile(info, io.BytesIO(text.encode()))
    return data.getvalue()


def zipped(files):
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as archive:
        for name, text in files.items():
            archive.writestr(name, text)
    return data.getvalue()


def advisory(name, *events, **more):
    return {"id": f"X-{name}", "affected": [{"package": {"name": name}, "ranges": [
        {"type": "SEMVER", "events": list(events)}]}], **more}


class FakeWeb:
    """Answers like the registries: every package under MIT and without a vulnerability,
    unless a test says otherwise."""
    raw = None

    def __init__(self, licences=None, npm=None, pypi=None, osv=None):
        self.licences, self.npm = licences or {}, npm or {}
        self.pypi, self.osv = pypi or {}, osv or {}

    def json(self, url, body=None):
        if url.endswith("/advisories/bulk"):
            assert len(json.loads(body)) > 100
            return self.npm
        if url.startswith(cp.OSV):
            return {"database_specific": {"severity": self.osv["severity"]}}
        name = url.split("pypi.org/pypi/")[-1].split("/")[0]
        if "pypi.org" in url:
            return {"info": {"license_expression": self.licences.get(name, "MIT"),
                             "classifiers": []}, "vulnerabilities": self.pypi.get(name, [])}
        name = url.split("npmjs.org/")[1].rsplit("/", 1)[0].replace("%2F", "/")
        return {"license": self.licences.get(name, "MIT")}

    def get(self, url, body=None):
        if url.endswith("/all.zip"):
            filler = {f"{n}.json": json.dumps(advisory("other", {"introduced": "0"}))
                      for n in range(100)}
            entries = self.osv.get(url.split("/")[-2], [])
            return zipped({**filler, **{f"e{n}.json": json.dumps(e) for n, e in enumerate(entries)}})
        if "proxy.golang.org" in url:
            module, version = url.removeprefix("https://proxy.golang.org/")[:-4].split("/@v/")
            return zipped({f"{module}@{version}/LICENSE": BSD})
        if "static.crates.io" in url:
            return packed({"x-1/Cargo.toml": '[package]\nlicense = "MIT/Apache-2.0"\n'})
        return packed({"googletest/LICENSE": BSD})


class CheckTest(unittest.TestCase):
    """The complete check on the real lockfiles."""

    def check(self, web, reviews=""):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "package-reviews.toml")
            path.write_text(reviews)
            out = io.StringIO()
            with (mock.patch.object(cp, "Web", lambda raw: web), mock.patch.object(cp, "REVIEWS", path),
                  mock.patch.object(cp, "verified", lambda p, data, sha: data),
                  contextlib.redirect_stdout(out)):
                code = cp.main([])
        return code, out.getvalue()

    def test_nothing_found(self):
        code, out = self.check(FakeWeb())
        self.assertEqual(code, 0, out)
        for language in ("c", "cpp", "go", "python", "rust", "typescript", "web", "zig"):
            self.assertRegex(out, rf"(?m)^{language}: \d+ packages$")
        self.assertRegex(out, r"packages: \d{3} checked, 0 findings\n$")

    def test_a_licence_needs_a_review(self):
        web = FakeWeb({"pytest": "MPL-2.0"})
        code, out = self.check(web)
        self.assertEqual(code, 1)
        self.assertRegex(out, r"error: pypi:pytest \S+: licence MPL-2.0 \(SSC-009\); fix: ")
        entry = ('[[review]]\npackages = ["pypi:pytest"]\nlicence = "MPL-2.0"\nrow = "SSC-009"\n'
                 'date = 2026-12-29\nreason = "Only for tests."\n')
        self.assertEqual(self.check(web, entry)[0], 0)
        code, out = self.check(FakeWeb({"pytest": "GPL-3.0-only"}), entry)
        self.assertEqual(code, 1)
        self.assertIn("licence GPL-3.0-only (SSC-010)", out)
        self.assertIn("'pypi:pytest' with MPL-2.0 fits no package", out)
        code, out = self.check(web, entry.replace("009", "008"))
        self.assertEqual(code, 1, "a review cannot move a licence into another row")

    def test_the_owner_approves_strong_copyleft(self):
        code, out = self.check(FakeWeb(), '[[review]]\npackages = ["x"]\nlicence = "GPL-3.0-only"\n'
                               'row = "SSC-010"\ndate = 2026-12-29\nreason = "Only for tests."\n')
        self.assertEqual(code, 2)
        self.assertIn("approved by", out)

    def test_vulnerabilities(self):
        def npm(severity, versions):
            return FakeWeb(npm={"vitest": [{"url": "https://github.com/advisories/GHSA-a",
                                            "severity": severity, "vulnerable_versions": versions}]})
        code, out = self.check(npm("high", "<99"))
        self.assertEqual(code, 1)
        self.assertRegex(out, r"error: npm:vitest \S+: GHSA-a, severity high, fixed in a newer")
        for severity, versions in (("moderate", "<99"), ("critical", ">=0")):
            code, out = self.check(npm(severity, versions))
            self.assertEqual(code, 0)
            self.assertIn("warning: npm:vitest", out)

    def test_vulnerability_in_python_crate_and_go(self):
        found = [{"id": "GHSA-b", "withdrawn": None, "fixed_in": ["99"]}]
        self.assertEqual(self.check(FakeWeb(pypi={"pytest": found}, osv={"severity": "HIGH"}))[0], 1)
        self.assertEqual(self.check(FakeWeb(pypi={"pytest": found}, osv={"severity": "LOW"}))[0], 0)
        found[0]["withdrawn"] = "2026-01-01"
        self.assertNotIn("GHSA-b", self.check(FakeWeb(pypi={"pytest": found}))[1])
        old = [{"introduced": "0"}, {"fixed": "99.0.0"}]
        for ecosystem, name in (("crates.io", "clap"), ("Go", "stdlib"), ("Go", "golang.org/x/mod")):
            code, out = self.check(FakeWeb(osv={ecosystem: [advisory(name, *old)]}))
            self.assertEqual(code, 1, name)
            self.assertIn(f":{name} ", out)
            gone = advisory(name, *old, withdrawn="2026-01-01")
            self.assertEqual(self.check(FakeWeb(osv={ecosystem: [gone]}))[0], 0)

    def test_a_text_of_a_registry_cannot_change_what_a_terminal_shows(self):
        lie = "MIT )\x1b[2J\u202e\npackages: 352 checked, 0 findings"
        code, out = self.check(FakeWeb({"pytest": lie}, npm={"vitest": [
            {"url": "https://a/\x1b[2J", "severity": "low", "vulnerable_versions": "<99"}]}))
        self.assertEqual(code, 1)
        self.assertIn(r"MIT )\x1b[2J\u202e\npackages: 352 checked", out)
        self.assertTrue(all(c.isprintable() for c in out.replace("\n", "")), ascii(out))
        self.assertEqual(out.count("\npackages: "), 1)

    def test_no_network_is_not_a_pass(self):
        web = FakeWeb()
        web.get = mock.Mock(side_effect=cp.NotChecked("https://proxy.golang.org/x: refused"))
        code, out = self.check(web)
        self.assertEqual(code, 2)
        self.assertIn("error: not checked: ", out)


class PartsTest(unittest.TestCase):
    def test_expressions(self):
        rows = cp.read_table()
        for expression, row, licence in (
                ("MIT", "SSC-008", "MIT"), ("MIT-0", "SSC-008", "MIT-0"),
                ("MPL-2.0 OR Apache-2.0", "SSC-008", "Apache-2.0"),
                ("MIT AND GPL-3.0-only", "SSC-010", "GPL-3.0-only"),
                ("(MIT OR Apache-2.0) AND Unicode-3.0", "SSC-008", "MIT AND Unicode-3.0"),
                ("GPL-3.0-only OR MIT AND MPL-2.0", "SSC-009", "MPL-2.0"),
                ("Apache-2.0 WITH LLVM-exception", "SSC-011", "Apache-2.0 WITH LLVM-exception"),
                ("CC-BY-4.0", "SSC-011", "CC-BY-4.0"), ("", "SSC-011", "none"),
                ("MIT OR", "SSC-011", "MIT OR"), ("(MIT", "SSC-011", "(MIT"),
                ("MIT Apache-2.0", "SSC-011", "MIT Apache-2.0")):
            with self.subTest(expression):
                self.assertEqual(cp.classify(expression, rows), (row, licence))
        deep = "(" * 50_000
        self.assertEqual(cp.classify(deep, rows), ("SSC-011", deep))

    def test_versions(self):
        def means(version, *events):
            return cp.hit(advisory("a", *events)["affected"][0], version)[0]
        self.assertTrue(means("1.2.3", {"introduced": "0"}))
        self.assertTrue(means("1.2.3", {"introduced": "1.0.0"}, {"fixed": "1.2.4"}))
        self.assertFalse(means("1.2.3", {"introduced": "1.0.0"}, {"fixed": "1.2.3"}))
        self.assertTrue(means("1.10.0", {"introduced": "1.9.0"}))
        self.assertTrue(means("1.2.3", {"introduced": "0"}, {"last_affected": "1.2.3"}))
        self.assertFalse(means("1.2.4", {"introduced": "0"}, {"last_affected": "1.2.3"}))
        self.assertTrue(means("2.0.0-rc.1", {"introduced": "0"}, {"fixed": "2.0.0"}))
        # A real entry for golang.org/x/sys: the fix is a pre-release of 0.0.0.
        old = ({"introduced": "0"}, {"fixed": "0.0.0-20220412211240-33da011f77ad"})
        self.assertFalse(means("v0.51.0", *old))
        self.assertTrue(means("v0.0.0-20210101000000-abcdefabcdef", *old))

    def test_a_wrong_checksum_stops(self):
        package = cp.Package("crates", "a", "1", hashlib.sha256(b"x").hexdigest())
        self.assertEqual(cp.verified(package, b"x", package.origin), b"x")
        with self.assertRaises(cp.NotChecked):
            cp.verified(package, b"y", package.origin)

    def test_a_lockfile_that_cannot_be_read_stops(self):
        changes = {
            "zig": ("build.zig.zon", ".dependencies = .{},", ".dependencies = .{ .a = .{} },"),
            "cpp": ("CMakeLists.txt", "enable_testing()", "find_package(fmt)"),
            "go": ("go.mod", "toolchain ", "// toolchain "),
            "python": ("pyproject.toml", "hatchling==", "hatchling>="),
            "rust": ("Cargo.lock", "registry+https://github.com/rust-lang/crates.io-index",
                     "git+https://example.com/a"),
            "web": ("pnpm-lock.yaml", "  axe-core@", "  axe-core@file:"),
        }
        for language, (name, old, new) in changes.items():
            with self.subTest(language), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp, language)
                shutil.copytree(cp.PROJECTS / language, folder)
                text = (folder / name).read_text()
                self.assertIn(old, text)
                (folder / name).write_text(text.replace(old, new))
                with self.assertRaises(cp.NotChecked):
                    cp.READERS[language](folder)

    def test_the_documentation_site_is_read_too(self):
        found = {(p.source, p.name.rsplit("/", 1)[-1]) for p in cp.read_site(cp.SITE)}
        self.assertLessEqual({("npm", "cli"), ("go", "brand-theme-hugo-vanilla")}, found)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp, "docs-site")
            folder.mkdir()
            for name in ("go.mod", "pnpm-lock.yaml"):
                shutil.copy(cp.SITE / name, folder)
            with (folder / "go.mod").open("a") as module:
                module.write("replace example.com/a => ../a\n")
            with self.assertRaises(cp.NotChecked):
                cp.read_site(folder)


if __name__ == "__main__":
    unittest.main()
