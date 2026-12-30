# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Tests of the touched tests and checks in a review record (feature specification
standards-change-review@v2, journeys C5 to C7), in temporary repositories."""
import json, re, shutil, sys, tempfile, time, tomllib, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from safeguard_cases import CASES
from support import REPO, commit_all, git, init_repo, run
from test_change_review import copy_data

SPEC = REPO / "docs/specs/standards-change-review/v2"
CATALOG = tomllib.loads((SPEC / "interfaces.toml").read_text())
KINDS = CATALOG["format"][0]["safeguard_kind"]
NAMED = CATALOG["kinds"]["named"]
TEST = "def test_{0}():\n    assert dbl({1}) == {1}\n    assert {0}\n"
RUFF = "[tool.ruff.lint.mccabe]\nmax-complexity = {}\n"


def test_of(name, number=1):
    return TEST.format(name, number)


class SafeguardTest(unittest.TestCase):
    """A repository with a branch `work`; `change` commits files before and after."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo, self.file = Path(tmp.name) / "repo", Path(tmp.name) / "review.toml"
        init_repo(self.repo)
        (self.repo / ".git/info/exclude").write_text("/scripts/standards.py\n/standards/\n")
        (self.repo / "scripts").mkdir()
        self.tool = Path(shutil.copy2(REPO / "scripts/standards.py", self.repo / "scripts"))
        copy_data(self.repo / "standards")
        commit_all(self.repo, "start")

    def put(self, files):
        for path, content in files.items():
            target = self.repo / path
            if content is None:
                target.unlink()
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content if isinstance(content, bytes) else content.encode())

    def change(self, before, after):
        self.put(before)
        self.put({"always.txt": f"{time.time_ns()}"})   # the change is never empty
        commit_all(self.repo, "before")
        self.put(after)
        self.put({"always.txt": f"{time.time_ns()}"})
        commit_all(self.repo, "after")

    def call(self, *args):
        return run(self.tool, "change-review", "--base", "HEAD~1", *args, cwd=self.repo)

    def record(self):
        r = self.call()
        self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout)
        return r.stdout

    def places(self, before, after):
        self.change(before, after)
        entries = tomllib.loads(self.record()).get("safeguard", [])
        self.assertEqual(entries, sorted(entries, key=lambda e: (e["file"], KINDS.index(e["kind"]))))
        self.assertEqual({e["state"] for e in entries}, {"open"} if entries else set())
        return [(e["file"], e["kind"], e["detail"]) for e in entries]

    def touched(self, path, before, after):
        """{kind: detail} of one changed file."""
        found = self.places({path: before}, {path: after})
        self.assertEqual({p for p, _, _ in found} - {path}, set())
        return {kind: detail for _, kind, detail in found}


class PlacesTest(SafeguardTest):
    """C5."""

    WANTED = {"remove": "test removed", "skip": "test skipped", "fewer": "fewer assertions",
              "value": "test changed", "case": "test changed", "mute": "finding suppressed"}
    # C has no mark for a skipped test, so its case removes the call. Where a language has
    # no named tests, a removed line is a changed test file.
    OTHER = {("c", "skip"): "test changed", **{
        (name, what): "test changed" for name in ("sql", "ansible") for what in ("remove", "fewer")}}

    def test_every_kind_in_every_language(self):
        """STC-016, STC-018, STC-020, STC-023."""
        schema = json.loads((REPO / "standards/schemas/repository-settings-v1.schema.json").read_text())
        languages = schema["properties"]["repository"]["properties"]["languages"]["items"]["enum"]
        self.assertEqual(sorted(CASES), sorted(languages))
        before, after, wanted = {}, {}, {}
        for language, (path, text, changes, _) in CASES.items():
            for what, (old, new) in changes.items():
                if what == "rename":
                    continue
                self.assertIn(old, text, (language, what))
                name = f"{language}-{what}/{path}"
                before[name], after[name] = text, text.replace(old, new, 1)
                wanted[name] = self.OTHER.get((language, what), self.WANTED[what])
        found = self.places(before, after)
        for name, kind in wanted.items():
            self.assertIn(kind, [k for p, k, _ in found if p == name], name)
        self.assertTrue(all(detail for _, _, detail in found))

    def test_details(self):
        """STC-020: the texts of the catalog."""
        first = "import pytest\n\n" + "\n".join(map(test_of, ("one", "two", "three")))
        skipped = "@pytest.mark.skip\ndef test_two"
        self.assertEqual(self.touched("tests/test_a.py", first, first.replace(
            test_of("one"), "").replace("def test_two", skipped).replace("    assert three\n", "")
            + "x = 1  # noqa: E701\n"), {
            "test removed": "test_one", "test skipped": "test_two: @pytest.mark.skip",
            "fewer assertions": "test_three (2 to 1)", "test changed": "test_three",
            "finding suppressed": "# noqa: E701 (0 to 1)"})

    def test_a_new_test_that_is_skipped(self):
        new = "import pytest\n@pytest.mark.skip\n" + test_of("new")
        self.assertEqual(self.touched("tests/test_a.py", "import pytest\n", new),
                         {"test skipped": "test_new: @pytest.mark.skip"})

    def test_settings(self):
        """STC-016.5 and STC-017.5."""
        table = 'schema = 1\n[checks]\nrunner = "scripts/check"\n'
        before = {"standards.toml": table, "scripts/check": "ruff check\n",
                  "scripts/check.sh": "pytest\n", "scripts/checks/other.txt": "a\n",
                  "ruff.toml": "line-length = 90\n", "pyproject.toml": '[project]\nversion = "1"\n',
                  "package.json": '{"version": "1", "scripts": {"lint": "eslint ."}}',
                  ".github/workflows/a.yml": "steps:\n  - uses: a/b@v1\n",
                  "Makefile": "all:\n\tcc a.c\ntest:\n\tpytest\n", ".githooks/pre-push": "check\n"}
        after = {"standards.toml": table + '[checks.merge]\nlint = "never"\n',
                 "scripts/check": "ruff check || true\n", "scripts/check.sh": "pytest || true\n",
                 "scripts/checks/other.txt": "b\n", "ruff.toml": "line-length = 200\n",
                 "pyproject.toml": '[project]\nversion = "2"\n' + RUFF.format(40),
                 "package.json": '{"version": "2", "scripts": {"lint": "true"}}',
                 ".github/workflows/a.yml": "steps:\n  - uses: a/b@v2 # new\n",
                 "Makefile": "all:\n\tcc b.c\ntest:\n\tpytest -x\n", ".githooks/pre-push": None}
        kind = "check settings changed"
        self.assertEqual(self.places(before, after), [
            (".githooks/pre-push", kind, "deleted"), ("Makefile", kind, "changed lines"),
            ("package.json", kind, "scripts"), ("pyproject.toml", kind, "tool.ruff"),
            ("ruff.toml", kind, "changed"), ("scripts/check", kind, "changed"),
            ("scripts/check.sh", kind, "changed"), ("standards.toml", kind, "checks")])

    def test_settings_in_files_that_hold_more(self):
        kind = "check settings changed"
        cases = (("setup.cfg", "[metadata]\nname = a\nversion = 1\n[flake8]\nmax-line-length = 90\n",
                  (("= 90", "= 200"),), (("version = 1", "version = 2"),)),
                 ("setup.cfg", "[options]\ninstall_requires =\n    a>=1\n[flake8]\nper-file-ignores =\n"
                  "    tests/*: S101\n[tool:pytest]\naddopts =\n    --cov-fail-under=90\n"
                  "filterwarnings =\n    error::A\n",
                  (("S101", "S101,F401"), ("=90", "=10"), ("error", "ignore")), (("a>=1", "a>=2"),)),
                 ("a.mk", "CFLAGS=-Wall\nX = '-Werror'\nY = -fsanitize=address\n",
                  (("-Wall", ""), ("'-Werror'", ""), ("-fsanitize=address", "")), ()),
                 ("Makefile", "all:\n\tcc a.c\nlint:\n\truff check src\n\tmypy src\n",
                  (("\tmypy src\n", ""), ("ruff check", "ruff check --exit-zero")), (("a.c", "b.c"),)),
                 ("CMakeLists.txt", 'project(a)\nadd_compile_options("-Wall" "-Werror")\n',
                  ((' "-Werror"', ""),), (("project(a)", "project(b)"),)),
                 ("Cargo.toml", '[package]\nversion = "1"\n[lib]\ntest = true\n',
                  (("true", "false"),), (('"1"', '"2"'),)))
        for path, text, places, none in cases:
            for old, new in places + none:
                with self.subTest(path=path, new=new):
                    self.assertIn(old, text)
                    self.assertEqual(kind in self.touched(path, text, text.replace(old, new)),
                                     (old, new) in places)
        flow = "steps: [{uses: a/b@v1, with: {strict: true}}]\n"
        path = ".github/workflows/a.yml"
        self.assertEqual(self.touched(path, flow, flow.replace("@v1", "@v2")), {})
        self.assertEqual(self.touched(path, flow, flow.replace("true", "false")), {kind: "changed"})

    def test_values_that_are_hard_to_compare(self):
        text = RUFF.format(9) + "a = 0x" + "f" * 6000 + "\nb = nan\n"
        self.assertEqual(self.touched("pyproject.toml", text, text + "c = 1\n"),
                         {"check settings changed": "tool.ruff"})
        self.assertEqual(self.touched("pyproject.toml", text, "#\n" + text), {})
        deep = '{"jest": ' + "[" * 3000 + "]" * 3000 + "}"
        self.assertEqual(self.touched("package.json", deep, deep.replace("}", ', "a": 1}')),
                         {"check settings changed": "not parsed"})
        self.assertEqual(self.places({}, {".secrets.baseline": b"x" * 1_200_000}),
                         [(".secrets.baseline", "check settings changed", "added")])

    def test_tables_of_cases_in_other_forms(self):
        body = "('n', ({a}) => {\n  expect(a).toBe(1);\n});\n"
        for head in ("it.each<{\n  a: number;\n}>([\n  {a: 1},\n])", "it.each([\n{a: 1},\n])"):
            with self.subTest(head=head):
                self.assertIn("fewer assertions", self.touched(
                    "a.test.ts", head + body, head + body.replace("  expect(a).toBe(1);\n", "")))

    def test_comments_above_a_rust_test(self):
        text = "// Why.\n// #[ignore]\n#[test]\nfn a() {\n    assert!(b());\n}\n"
        self.assertEqual(self.touched("src/a.rs", text, text.replace("// #[ig", "#[ig")),
                         {"test skipped": "a: #[ignore"})
        self.assertEqual(self.touched("src/a.rs", text, text.replace("Why", "Because")), {})

    def test_marks_and_paths_of_other_forms(self):
        """Forms that the trial data did not hold."""
        test = test_of("a")
        for path in ("app/tests.py", "app/a_unittest.py"):
            self.assertEqual(self.touched(path, test, ""), {"test removed": "test_a"}, path)
        for path, text, old, new, kind in (
                ("tests/site.yml", "- command: a\n", "a\n", "a\n  ignore_errors: True\n", "test skipped"),
                ("tests/site.yml", "- command: a\n", "a\n", "a\n  failed_when: False\n", "test skipped"),
                ("a.py", "x = 1\n", "1\n", "1  # NOQA\n", "finding suppressed"),
                ("a.py", "x = 1\n", "x", "# flake8: noqa\nx", "finding suppressed"),
                ("a.py", "x = 1\n", "x", "# pylint: disable-next=invalid-name\nx", "finding suppressed"),
                ("a.py", "x = 1\n", "x", "# pylint: skip-file\nx", "finding suppressed"),
                ("a.rs", "fn a() {}\n", "fn", "#[allow(\n    dead_code,\n)]\nfn", "finding suppressed"),
                ("b.rs", "#[test] fn one() {\n    assert!(a());\n}\n", "a()", "b()", "test changed"),
                ("b.rs", "#[test]\n// Why.\nfn one() {\n    assert!(a());\n}\n", "a()", "b()",
                 "test changed"),
                ("a.test.ts", "it('a', () => {\n  expect(1).toBe(1);\n});\n", "  expect", "  // expect",
                 "fewer assertions"),
                ("a_test.go", "func TestA(t *testing.T) {\n\tt.Fatal(1)\n}\n", "\tt.F", "\t// t.F",
                 "fewer assertions")):
            with self.subTest(path=path, new=new):
                self.assertIn(kind, self.touched(path, text, text.replace(old, new, 1)))
        steps = "test('a', async () => {\n  await test.step('go', () => {\n    expect(1).toBe(1);\n  });\n});\n"
        self.assertEqual(self.touched("b.test.ts", steps, ""), {"test removed": "a"})

    def test_files_that_do_not_parse(self):
        """STC-017.5, and a Python file with a wrong syntax."""
        self.assertEqual(self.touched("pyproject.toml", RUFF.format(9), "[tool\n"),
                         {"check settings changed": "not parsed"})
        text = "def broken(:\n" + test_of("a")
        self.assertEqual(self.touched("tests/test_b.py", text, text.replace("1) == 1", "1) == 2")),
                         {"test changed": "test_a"})

    def test_not_read(self):
        """STC-016.7: also source files; a new file only if it is of a language."""
        big, odd = b"x = 1\n" * 200_000, b"x = '\xff'\n"
        found = self.places({"src/big.py": big, "tests/odd.txt": odd, "src/data.bin": odd},
                            {"src/big.py": big + b"y\n", "tests/odd.txt": odd * 2,
                             "src/data.bin": odd * 2, "tests/new.bin": odd, "tests/new.sql": odd})
        self.assertEqual(found, [("src/big.py", "not read", "larger than 1000000 bytes"),
                                 ("tests/new.sql", "not read", "not UTF-8"),
                                 ("tests/odd.txt", "not read", "not UTF-8")])

    def test_files_of_any_form_and_links(self):
        """STC-018, STC-024."""
        (self.repo / "tests").mkdir()
        (self.repo / "tests/link").symlink_to("a.txt")
        self.put({"tests/a.txt": "one\n", "tests/gone.txt": "gone\n", "tests/long.json": "a" * 1500 + "1"})
        commit_all(self.repo, "before")
        (self.repo / "tests/link").unlink()
        (self.repo / "tests/link").symlink_to("b.txt")
        self.put({"tests/a.txt": "two\n", "tests/gone.txt": None, "tests/long.json": "a" * 1500 + "2"})
        commit_all(self.repo, "after")
        entries = tomllib.loads(self.record())["safeguard"]
        self.assertEqual([(e["file"], e["kind"], e["detail"]) for e in entries], [
            ("tests/a.txt", "test changed", "lines of a file without named tests"),
            ("tests/gone.txt", "test removed", "whole file"),
            ("tests/link", "test changed", "lines of a file without named tests"),
            ("tests/long.json", "test changed", "lines of a file without named tests")])

    def test_moves_that_are_places(self):
        """STC-017.1: out of the test files, with another content, or only one for two."""
        self.assertEqual(self.places({"tests/test_a.py": test_of("a")},
                                     {"tests/test_a.py": None, "old/unused.py": test_of("a")}),
                         [("tests/test_a.py", "test removed", "test_a")])
        one = 'test("adds", () => expect(add(1, 2)).toBe(3));\n'
        self.assertEqual(self.touched("a.test.ts", one, 'test("x", () => {});\n'),
                         {"test removed": "adds"})
        self.assertEqual(self.places({"tests/test_b.py": test_of("b"), "tests/test_c.py": test_of("b")},
                                     {"tests/test_b.py": None, "tests/test_c.py": None,
                                      "tests/test_d.py": test_of("b")}),
                         [("tests/test_c.py", "test removed", "test_b")])

    def test_a_mark_inside_the_name(self):
        """STC-017.1: a new name that switches the test off is no mere rename."""
        gtest = "TEST(Calc, Adds) {\n  EXPECT_EQ(add(1, 2), 3);\n}\n"
        self.assertEqual(self.touched("tests/a_test.cpp", gtest, gtest.replace("Adds", "DISABLED_Adds")),
                         {"test removed": "Calc, Adds", "test skipped": "Calc, DISABLED_Adds: DISABLED_Adds"})
        off = gtest.replace("Adds", "DISABLED_A")
        self.assertEqual(self.touched("tests/c_test.cpp", off, off.replace("ED_A", "ED_B")), {})
        catch = 'TEST_CASE("adds", "[math]") {\n  REQUIRE(add(1, 2) == 3);\n}\n'
        self.assertIn("test skipped", self.touched("tests/b_test.cpp", catch, catch.replace(
            "[math]", "[.math]")))

    def test_a_mark_that_moves_to_another_test(self):
        mark, one, two = "@pytest.mark.skip\n", test_of("one"), test_of("two")
        self.assertEqual(self.touched("tests/test_a.py", mark + one + two, one + mark + two), {
            "test skipped": "test_two: @pytest.mark.skip", "test changed": "test_one"})

    def test_indentation(self):
        """STC-017.3."""
        text = "def test_a():\n    if ready:\n        go()\n    assert done\n"
        self.assertEqual(self.touched("tests/test_a.py", text, text.replace(
            "    assert", "        assert")), {"test changed": "test_a"})
        self.assertEqual(self.touched(".yamllint", "a:\n  b: 1\nc: 2\n", "a:\n  b: 1\n  c: 2\n"),
                         {"check settings changed": "changed"})
        self.assertEqual(self.touched("ruff.toml", "a = [\n1]\n", "a =  [\n\n  1]\n"), {})

    def test_fewer_cases_and_other_attributes(self):
        many = '@pytest.mark.parametrize("a", [\n    1,\n    2,\n])\n' + test_of("a")
        self.assertEqual(self.touched("tests/test_a.py", many, many.replace("    2,\n", "")),
                         {"test changed": "test_a"})
        self.assertEqual(self.touched("src/a.rs", "fn one() {\n    a();\n}\n", "fn one() {\n}\n"), {})

    def test_names(self):
        """STC-020 and STC-024: equal, many, long, and strange names."""
        twice = test_of("a", 1) + test_of("a", 2)
        self.assertEqual(self.touched("tests/test_a.py", twice, twice.replace("dbl(2)", "dbl(3)")),
                         {"test changed": "test_a #2"})
        many = "".join(test_of(f"n{i}") for i in range(12))
        names = ", ".join(f"test_n{i}" for i in range(10))
        self.assertEqual(self.touched("tests/test_b.py", many, "x = 1\n"),
                         {"test removed": f"{names}, and 2 more"})
        long = f'test("{"a" * 150}", () => {{}});\ntest("bell \x07\u2028", () => {{}});\n'
        self.assertEqual(self.touched("a.test.ts", long, ""), {
            "test removed": "a" * 97 + "..., bell \\x07"})


class NoPlaceTest(SafeguardTest):
    """C6."""

    def test_new_moved_renamed_and_indented_tests(self):
        """STC-017, STC-023."""
        before, after = {}, {}
        for language, (path, text, changes, new) in CASES.items():
            name = f"{language}-{{}}/{path}"
            before[name.format("new")], after[name.format("new")] = text, text + new
            before[name.format("space")], after[name.format("space")] = text, "\n" + text
            other = name.format("move").replace("a.", "b.")
            if language in NAMED and other != name.format("move"):
                before[name.format("move")] = text
                after.update({name.format("move"): None, other: text})
            if language in NAMED and language != "c":   # C names the test at its call too
                before[name.format("rename")] = text
                after[name.format("rename")] = text.replace(*changes["rename"])
        self.assertEqual(self.places(before, after), [])

    def test_indented_as_a_whole(self):
        before = "class TestA:\n    x = 1\n\n" + test_of("a")
        after = before.replace(test_of("a"), "".join(
            f"    {line}" for line in test_of("a").splitlines(True)))
        self.assertEqual(self.touched("tests/test_a.py", before, after), {})

    def test_a_new_test_in_front_of_one_with_the_same_name(self):
        self.assertEqual(self.touched("tests/test_a.py", test_of("a", 1), test_of("a", 2) + test_of("a", 1)), {})

    def test_moved_with_its_marks(self):
        test = ('@pytest.mark.skip\n@pytest.mark.parametrize("a", [\n    1,\n])\n' + test_of("a"))
        rest = "import pytest\n\n"
        self.assertEqual(self.places(
            {"tests/test_a.py": rest + test, "tests/test_b.py": rest},
            {"tests/test_a.py": rest, "tests/test_b.py": rest + test}), [])

    def test_a_new_test_behind_the_last_one_of_a_block(self):
        block = "describe('a', () => {\n  it('one', () => {\n    expect(1).toBe(1);\n  });\n});\n"
        new = "  it('two', () => {\n    expect(2).toBe(2);\n  });\n});\n"
        self.assertEqual(self.touched("a.test.ts", block, block.removesuffix("});\n") + new), {})


class AnswersTest(SafeguardTest):
    """C5.2: the answers in the record."""

    def setUp(self):
        super().setUp()
        self.change({"tests/test_a.py": test_of("a"), "ruff.toml": "a = 1\n"},
                    {"tests/test_a.py": "x = 1\n", "ruff.toml": "a = 2\n"})
        files, *places = self.record().split("[[safeguard]]")
        self.files = files.replace('state = "open"\n', 'state = "reviewed"\n')
        self.harmless = "[[safeguard]]" + places[0].replace("open", "harmless") + 'reason = "x"\n'
        self.approved = ("[[safeguard]]" + places[1].replace("open", "approved")
                         + 'reason = "y"\napprover = "Dana"\n')
        self.places_open = places

    def check(self, *parts):
        self.file.write_text("".join(parts))
        return self.call("--check", str(self.file))

    def fails(self, r, *texts):
        self.assertEqual((r.returncode, r.stderr), (1, ""), r.stdout)
        self.assertEqual(len(r.stdout.splitlines()), len(texts), r.stdout)
        for line, text in zip(r.stdout.splitlines(), texts):
            self.assertIn(text, line)
            self.assertIn("; fix: ", line)

    def test_answered(self):
        """STC-021, STC-011."""
        r = self.check(self.files, self.harmless, self.approved)
        self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout)
        self.assertIn("tests and checks: 1 harmless, 1 approved\n"
                      "  harmless: ruff.toml: check settings changed: changed (reason: x)\n"
                      "  approved by Dana: tests/test_a.py: test removed: test_a (reason: y)\n",
                      r.stdout)

    def test_gaps(self):
        """STC-021: all in one run."""
        where = ("ruff.toml: check settings changed: ", "tests/test_a.py: test removed: ")
        self.fails(self.check(self.files), where[0] + "missing in the record",
                   where[1] + "missing in the record")
        self.fails(self.check(self.files, *("[[safeguard]]" + p for p in self.places_open)),
                   where[0] + "state is open", where[1] + "state is open")
        self.fails(self.check(self.files, self.harmless.replace('reason = "x"\n', ""),
                              self.approved.replace('"Dana"', '" "')),
                   where[0] + "harmless without a reason", where[1] + "approved without an approver")
        self.fails(self.check(self.files, self.harmless, self.harmless,
                              self.approved.replace("test_a\"", "test_b\"").replace("approved", "fine"),
                              self.harmless.replace("ruff.toml", "other.toml")),
                   where[0] + "listed twice", where[1] + "detail is not test_a",
                   where[1] + "state is fine", "other.toml: check settings changed: not part")
        self.fails(self.check(self.files, self.harmless + "more = 1\n", self.approved),
                   "safeguard 1: unknown key more")

    def test_the_record_explains_itself(self):
        """STC-005 and the picture on the approval page."""
        design = (SPEC / "design/empty.txt").read_text()
        help_text = self.record().split("# Add each finding")[0]
        self.assertIn(help_text, design)


class DataTest(SafeguardTest):
    """C7."""

    def lint(self, old, new):
        data = self.repo / "standards/safeguards.toml"
        text = (REPO / "standards/safeguards.toml").read_text()
        self.assertIn(old, text)
        data.write_text(text.replace(old, new, 1))
        return self.call()

    def test_faults_of_the_data(self):
        """STC-019."""
        self.change({}, {})
        for old, new, cause in (
                ('id = "zig"', 'id = "zog"', "zig: has no entry"),
                ('id = "zig"', 'id = "c"', "zig: has no entry"),
                ("'\\berror\\.SkipZigTest\\b'", "'(error'", "zig.skip: (error is not valid"),
                ("test = ['^func (?P<name>", "test = ['^func (?P<other>", "has no group name"),
                ("'\\berror\\.SkipZigTest\\b'", "'a{99999999999}'", "is not valid"),
                ("schema = 1", "schema = 2", "schema: ")):
            r = self.lint(old, new)
            self.assertEqual(r.returncode, 1, new)
            self.assertIn("safeguards.toml: ", r.stdout + r.stderr)
            self.assertIn(cause, r.stdout + r.stderr)

    def test_a_bundle_without_the_data(self):
        """STC-019: said on standard error, in the record, and in the summary."""
        self.change({"ruff.toml": "a = 1\n"}, {"ruff.toml": "a = 2\n"})
        (self.repo / "standards/safeguards.toml").unlink()
        r = self.call()
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stderr, "note: change-review: this bundle has no safeguards.toml, so "
                         "touched tests and checks are not listed\n")
        self.assertIn("# This bundle has no safeguards.toml", r.stdout)
        self.file.write_text(r.stdout.replace('state = "open"\n', 'state = "reviewed"\n'))
        r = self.call("--check", str(self.file))
        self.assertIn("\ntests and checks: not looked for\n", r.stdout)

    def test_hostile_files(self):
        """STC-014: long and many lines that nearly fit a pattern."""
        parts = [" ", "test", "#[", "it.a(", "(", '"', "def test", "// ", "skip ", "assert", "["]
        files = {}
        for language, (path, *_) in CASES.items():
            for n, part in enumerate(parts):
                line = (part * 1000)[:999] + "\n"
                files[f"{language}{n}/{path}"] = line * 60
            files[f"{language}-one/{path}"] = "test(a " * 9_000 + "\n"
        files["tests/test_same.py"] = "def test_a(): pass\n" * 20_000
        files["tests/test_many.py"] = "".join(f"def test_a(): {n}\n" for n in range(20_000))
        files["src/inline.rs"] = "#[inline] fn a() {}\n" * 20_000
        files["src/test.rs"] = "#[test] fn a() {}\n" * 20_000
        started = time.monotonic()
        self.places(files, {name: text + "zz\n" for name, text in files.items()})
        # 180 files of 60,000 bytes in two states: ten times 1,000,000 bytes in two states.
        self.assertLess(time.monotonic() - started, 20)


if __name__ == "__main__":
    unittest.main()
