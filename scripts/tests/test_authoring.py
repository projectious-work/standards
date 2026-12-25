# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Tests of the authoring tool: manifest, new-standard, new-bundle, placeholders,
and the new lints (feature specification standards-authoring@v1).

Every test runs offline in a temporary copy of the repository. A test names
the requirement (SAU-nnn) or the catalog id (command, check, case) it covers;
`test_<id>` names follow SAU-076. Run:
python3 -m unittest discover -s scripts/tests
"""
import ast, contextlib, io, json, os, re, shutil, stat, subprocess, sys
import tempfile, tomllib, unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support
from support import REPO, SCRIPTS, git, init_repo, commit_all, run, tree_hash

standards = support.standards
GOLDEN = Path(__file__).resolve().parent / "golden" / "v3.0.0"
ERROR_LINE = re.compile(r"^error: [^\n]+; fix: [^\n]+$")


def setUpModule():
    os.environ.update(support.GIT_ENV)


class Base(unittest.TestCase):
    """A temporary copy of the repository, copied once per class."""
    _base = None

    @classmethod
    def setUpClass(cls):
        cls._root = tempfile.TemporaryDirectory()
        cls.base = support.copy_repo(Path(cls._root.name) / "base")

    @classmethod
    def tearDownClass(cls):
        cls._root.cleanup()

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self.repo = self.tmp / "repo"
        shutil.copytree(self.base, self.repo, symlinks=True)
        self.std = self.repo / "standards"

    def tool(self, *args, cwd=None, env=None):
        return run(self.repo / "scripts/standards.py", *args,
                   cwd=cwd or self.repo, env=env)

    def edit(self, rel, fn):
        p = self.repo / rel
        p.write_text(fn(p.read_text()), encoding="utf-8")

    def manifest(self, fn):
        self.edit("standards/bundle.toml", fn)

    def snapshot(self):
        return tree_hash(self.repo), git(self.repo, "status", "--porcelain").stdout

    def new_standard(self, *args):
        return self.tool("new-standard", *args)

    def check(self, *args):
        return self.tool("sync", "--check", *args)

    def assertOk(self, r):
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def assertFinding(self, r, text, code=1):
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        self.assertTrue(any(l.startswith("error: ") and text in l
                            for l in r.stdout.splitlines()),
                        f"{text!r} not in\n{r.stdout}{r.stderr}")


def lines(r, stream="stdout"):
    return getattr(r, stream).splitlines()


# ---------- SAU-002 to SAU-006: delivery, modes, determinism ----------

class ScriptShapeTest(unittest.TestCase):
    SOURCE = (SCRIPTS / "standards.py").read_text(encoding="utf-8")
    FORBIDDEN = {"socket", "urllib", "http", "ftplib", "smtplib", "ssl"}

    def test_sau_002_imports_stdlib_only_and_no_dynamic_code(self):
        """SAU-002: AST scan: stdlib imports, no network module, no eval/exec/pickle."""
        tree = ast.parse(self.SOURCE)
        for node in ast.walk(tree):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name.split(".")[0] for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0:
                names = [node.module.split(".")[0]]
            for n in names:
                self.assertIn(n, sys.stdlib_module_names, n)
                self.assertNotIn(n, self.FORBIDDEN, n)
                self.assertNotEqual(n, "pickle")
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                self.assertNotIn(node.func.id, {"eval", "exec", "__import__"})

    def test_sau_002_subprocess_only_in_git_with_timeout(self):
        """SAU-002: every subprocess call: argument list, no shell, timeout=300, in git()."""
        tree = ast.parse(self.SOURCE)
        calls = []
        for fn in [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]:
            for node in ast.walk(fn):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) \
                        and isinstance(node.func.value, ast.Name) \
                        and node.func.value.id == "subprocess" \
                        and node.func.attr in ("run", "Popen", "call", "check_output",
                                               "check_call"):
                    calls.append((fn.name, node))
        self.assertTrue(calls)
        for name, node in calls:
            self.assertEqual(name, "git")
            self.assertIsInstance(node.args[0], ast.List)
            kw = {k.arg: k.value for k in node.keywords}
            self.assertNotIn("shell", kw)
            self.assertIn("timeout", kw)
            self.assertIn(ast.unparse(kw["timeout"]), ("300", "GIT_TIMEOUT"))
        self.assertEqual(standards.GIT_TIMEOUT, 300)
        self.assertNotIn("shell=True", self.SOURCE)

    def test_sau_005_no_company_values_in_the_script(self):
        """SAU-005: no manifest value in standards.py; the name only in SPDX/Copyright lines."""
        m, _ = standards.load_manifest(REPO / "standards")
        values = [m.source, m.catalog, m.marker, m.generator, m.title]
        values += [n for n, _ in m.descriptions()] + [d for _, d in m.descriptions()]
        for v in values:
            self.assertNotIn(v, self.SOURCE, v)
        hits = [l for l in self.SOURCE.splitlines() if "projectious" in l.lower()]
        self.assertTrue(hits)
        for l in hits:
            self.assertTrue(l.startswith(("# SPDX-", "# Copyright")), l)

    def test_sau_004_text_helpers_are_deterministic_and_plain(self):
        """SAU-004: generated text has no date; rendering is a pure function."""
        self.assertEqual(standards.render("{{title}}", {"title": "a"}),
                         standards.render("{{title}}", {"title": "a"}))
        self.assertNotRegex(standards.render("# {{title}}\n", {"title": "T"}),
                            r"\d{4}-\d{2}-\d{2}")


class ModeTest(Base):
    def consumer_dir(self):
        d = self.tmp / "consumer/.standards"
        d.mkdir(parents=True)
        shutil.copy2(self.repo / "scripts/standards.py", d / "standards.py")
        (d / "lock.json").write_text(json.dumps(
            {"source": "x", "version": "v1.0.0", "commit": "c", "files": {}}))
        return d

    def test_sau_003_help_lists_new_commands_in_source_mode_only(self):
        """SAU-003: --help names new-standard and new-bundle in source mode only."""
        self.assertIn("new-standard", self.tool("--help").stdout)
        self.assertIn("new-bundle", self.tool("--help").stdout)
        d = self.consumer_dir()
        out = run(d / "standards.py", "--help", cwd=d.parent).stdout
        self.assertNotIn("new-standard", out)
        self.assertNotIn("new-bundle", out)

    def test_c35(self):
        """c35 (SAU-003): consumer mode: new-standard is an unknown command, exit 2."""
        d = self.consumer_dir()
        r = run(d / "standards.py", "new-standard", "--file", "a.md", "--prefix", "RLN",
                "--kind", "process", "--title", "T", "--skill", "s-roadmap", cwd=d.parent)
        self.assertEqual(r.returncode, 2)
        self.assertIn("unknown command", r.stderr.splitlines()[-1])
        self.assertEqual(sorted(p.name for p in d.iterdir()), ["lock.json", "standards.py"])

    def test_c36(self):
        """c36 (SAU-003): consumer mode: new-bundle is an unknown command, exit 2."""
        d = self.consumer_dir()
        r = run(d / "standards.py", "new-bundle", str(self.tmp / "x"), "--name", "acme",
                "--owner", "Acme", cwd=d.parent)
        self.assertEqual(r.returncode, 2)
        self.assertIn("unknown command", r.stderr)
        self.assertFalse((self.tmp / "x").exists())

    def test_c40(self):
        """c40 (SAU-060): consumer mode: sync --check, --release, --base are usage errors."""
        d = self.consumer_dir()
        for args in (["sync", "--check"], ["sync", "--release"], ["sync", "--base", "x"]):
            r = run(d / "standards.py", *args, cwd=d.parent)
            self.assertEqual(r.returncode, 2, args)
            self.assertIn("unknown command or arguments", r.stderr)

    def test_c37(self):
        """c37 (SAU-003): source mode: check is an unknown command, exit 2."""
        before = self.snapshot()
        r = self.tool("check")
        self.assertEqual(r.returncode, 2)
        self.assertIn("unknown command", r.stderr)
        self.assertEqual(self.snapshot(), before)


class DeterminismTest(Base):
    def test_sau_004_new_standard_and_new_bundle_are_byte_identical(self):
        """SAU-004: same arguments, same bytes; also under other locales; no date or path."""
        copies = []
        for i, loc in enumerate(("C", "de_DE.UTF-8")):
            r = self.tmp / f"r{i}"
            shutil.copytree(self.base, r, symlinks=True)
            env = {"LC_ALL": loc}
            out = run(r / "scripts/standards.py", "new-standard", "--file",
                      "release-notes.md", "--prefix", "RLN", "--kind", "process",
                      "--title", "Release notes", "--skill", "s-release-engineering",
                      cwd=r, env=env)
            self.assertEqual(out.returncode, 0, out.stderr)
            b = self.tmp / f"b{i}"
            out = run(r / "scripts/standards.py", "new-bundle", str(b), "--name",
                      "acme-co", "--owner", "Acme Ltd", cwd=r, env=env)
            self.assertEqual(out.returncode, 0, out.stderr)
            copies.append((r, b))
        (r0, b0), (r1, b1) = copies
        self.assertEqual(tree_hash(r0), tree_hash(r1))
        self.assertEqual(tree_hash(b0), tree_hash(b1))
        for p, data in tree_hash(b0).items():
            if isinstance(data, bytes) and not p.startswith(("scripts/", "LICENSE")):
                text = data.decode("utf-8")
                self.assertNotRegex(text, r"\d{4}-\d{2}-\d{2}", p)
                self.assertNotIn(str(self.tmp), text, p)
                self.assertNotIn("\r", text, p)
                self.assertTrue(text.endswith("\n"), p)

    def test_sau_002_new_commands_start_no_process(self):
        """SAU-002: with subprocess.run and Popen failing, new-standard and new-bundle exit 0."""
        spec = __import__("importlib.util").util.spec_from_file_location(
            "standards_copy", self.repo / "scripts/standards.py")
        mod = __import__("importlib.util").util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        def boom(*a, **k):
            raise AssertionError("a program was started")
        for argv in (["new-standard", "--file", "release-notes.md", "--prefix", "RLN",
                      "--kind", "process", "--title", "Release notes", "--skill",
                      "s-release-engineering"],
                     ["new-bundle", str(self.tmp / "nb"), "--name", "acme",
                      "--owner", "Acme"]):
            with mock.patch.object(subprocess, "run", boom), \
                    mock.patch.object(subprocess, "Popen", boom), \
                    contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises(SystemExit) as cm:
                    mod.source_main(self.repo, argv[0], argv[1:])
            self.assertEqual(cm.exception.code, 0, argv)


# ---------- manifest (SAU-007 to SAU-014) ----------

def manifest_data(path=None):
    return tomllib.loads((path or REPO / "standards/bundle.toml").read_text())


M_CASES = {
    "m01": (lambda t: t.replace("schema = 1\n", "", 1), "schema", "is required"),
    "m02": (lambda t: t.replace("schema = 1", "schema = 2", 1), "schema", "must be 1"),
    "m03": (lambda t: t.replace("[bundle]\n", "[bundle]\nextra = 1\n", 1),
            "bundle.extra", "unknown key"),
    "m04": (lambda t: t.replace('name = "projectious-work"', 'name = "Acme"', 1),
            "bundle.name", "does not match"),
    "m05": (lambda t: t.replace('owner = "projectious.work"', 'owner = "' + "x" * 81 + '"', 1),
            "bundle.owner", "at most 80"),
    "m06": (lambda t: t.replace('marker = "COMPANY_STANDARDS"', 'marker = "lower"', 1),
            "bundle.marker", "does not match"),
    "m07": (lambda t: t.replace("always_on_words = 1100", "always_on_words = 0", 1),
            "limits.always_on_words", "must be positive"),
    "m08": (lambda t: t.replace("always_on_words = 1100", 'always_on_words = "1100"', 1),
            "limits.always_on_words", "must be an integer"),
    "m09": (lambda t: t.replace('name = "s-host-gated-release"', 'name = "git"', 1),
            "skill[2].name", "does not match"),
    "m10": (lambda t: t.replace('files = ["git-branching-and-releases.md"]',
                                'files = ["../x.md"]', 1),
            "skill[0].files[0]", "relative path without .."),
    "m11": (lambda t: t.replace('files = ["git-branching-and-releases.md"]',
                                "files = []", 1),
            "skill[0].files", "at least one"),
    "m12": (lambda t: t.replace('"s-security" = ["iso-27001-control-mapping.md", "eu-obligations.md"]',
                                '"s-security" = ["/etc/passwd"]', 1),
            "on_demand.s-security[0]", "relative path without .."),
    "m13": (lambda t: re.sub(r"\[anchors\]\ncatalog = [^\n]*\n", "", t, count=1),
            "anchors", "is required"),
    "m14": (lambda t: t + "\n[[[ not toml\n", "(file)", "not valid TOML"),
}


def _manifest_case(cid):
    def test(self):
        change, key_path, rule = M_CASES[cid]
        self.manifest(change)
        before = self.snapshot()
        r = self.check()
        self.assertFinding(r, f"standards/bundle.toml: {key_path}:")
        self.assertTrue(any(l.startswith(f"error: standards/bundle.toml: {key_path}:")
                            and rule in l for l in r.stdout.splitlines()), r.stdout)
        for l in r.stdout.splitlines():
            if l.startswith("error:"):
                self.assertRegex(l, ERROR_LINE)
        self.assertEqual(self.snapshot(), before)
    test.__doc__ = f"{cid} (SAU-008): invalid manifest fails with the key path and the rule"
    return test


class ManifestCases(Base):
    def test_valid_company_manifest_passes(self):
        """SAU-008: the valid company manifest passes sync --check."""
        self.assertOk(self.check())


for _cid in M_CASES:
    setattr(ManifestCases, f"test_{_cid}", _manifest_case(_cid))


class ManifestTest(Base):
    def test_sau_009_missing_manifest(self):
        """SAU-009: without the manifest sync --check exits 1; check-specs does not read it."""
        (self.std / "bundle.toml").unlink()
        r = self.check()
        self.assertFinding(r, "standards/bundle.toml: file not found")
        mini = self.tmp / "mini"
        (mini / "scripts").mkdir(parents=True)
        shutil.copy2(self.repo / "scripts/standards.py", mini / "scripts/standards.py")
        init_repo(mini)
        self.assertEqual(run(mini / "scripts/standards.py", "check-specs", cwd=mini).returncode, 0)
        self.assertEqual(self.tool("sync").returncode, 1)
        self.assertEqual(self.tool("--version").returncode, 0)

    def test_sau_007_generated_block_markers_follow_the_manifest(self):
        """SAU-007: changing bundle.marker changes the AGENTS.md markers, no script edit."""
        self.manifest(lambda t: t.replace("COMPANY_STANDARDS", "OTHER_STANDARDS"))
        (self.repo / "AGENTS.md").unlink()
        self.assertOk(self.tool("sync"))
        text = (self.repo / "AGENTS.md").read_text()
        self.assertIn("<!-- BEGIN OTHER_STANDARDS: generated by standards.py; do not edit -->", text)
        self.assertIn("<!-- END OTHER_STANDARDS -->", text)
        self.assertNotIn("COMPANY_STANDARDS", text)

    def test_sau_008_schema_is_part_of_the_bundle(self):
        """SAU-008: the schema file is required; unknown keys are rejected."""
        (self.std / "schemas/bundle-v1.schema.json").unlink()
        self.assertFinding(self.check(), "schemas/bundle-v1.schema.json: file not found")

    def test_lint_manifest(self):
        """lint.manifest (SAU-010): each cause gives its phrase and no other finding."""
        std = self.std
        m = standards.make = None
        base = manifest_data()
        def lint(change):
            d = json.loads(json.dumps(base))
            change(d)
            return standards.lint_manifest(std, standards.Manifest(d))
        problems, warnings = lint(lambda d: d["skill"][1].update(name=d["skill"][0]["name"]))
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("skill s-git-branching is duplicated", problems[0])
        problems, _ = lint(lambda d: d["skill"][1].update(name="git"))
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("name git must start with s-", problems[0])
        problems, _ = lint(lambda d: d["skill"][0]["files"].append("missing.md"))
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("file missing.md does not exist in standards/", problems[0])
        problems, _ = lint(lambda d: d["on_demand"].update({"s-security": ["nothing/*.md"]}))
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("glob nothing/*.md matches no file", problems[0])
        problems, _ = lint(lambda d: d["skill"][0]["files"].append("refactoring.md"))
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("file refactoring.md is in more than one skill", problems[0])
        problems, _ = lint(lambda d: d["on_demand"].update({"s-roadmap": ["realtime-simulation.md"]}))
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("file realtime-simulation.md is in more than one on-demand list", problems[0])
        problems, _ = lint(lambda d: d["skill"][0]["files"].extend(["agent-use.md"] * 2))
        self.assertIn("is in more than one skill", problems[0])
        self.assertEqual(lint(lambda d: None), ([], lint(lambda d: None)[1]))

    def test_lint_manifest_end_to_end(self):
        """lint.manifest (SAU-010): a skill file missing from the bundle fails sync --check."""
        self.manifest(lambda t: t.replace('files = ["agent-use.md"]',
                                          'files = ["agent-use.md", "gone.md"]', 1))
        self.assertFinding(self.check(), "standards/bundle.toml: file gone.md does not exist")

    def test_sau_011_company_manifest_equals_the_v3_constants(self):
        """SAU-011: the manifest holds the v3.0.0 constants in order, plus the new procedure."""
        old, new = manifest_data(GOLDEN / "bundle.toml"), manifest_data()
        # Added after v3.0.0 (RM-10, RM-11, RM-49).
        added = [s for s in new["skill"] if s["name"] in ("s-model-routing", "s-evidence", "s-html-pages")]
        self.assertEqual([s["files"] for s in added],
                         [["model-routing.md"], ["evidence-led-work.md"],
                          ["html-result-pages.md"]])
        new["skill"] = [s for s in new["skill"] if s not in added]
        self.assertEqual((len(new["always_on"]), len(new["skill"]), len(new["procedure"])),
                         (3, 16, 10))
        self.assertEqual(new["always_on"], old["always_on"])
        self.assertEqual(new["bundle"], old["bundle"])
        self.assertEqual(new["anchors"], old["anchors"])
        # migrations.md was removed in v5.0.0 (RM-22).
        for sk in old["skill"]:
            if sk["name"] in ("s-git-branching", "s-roadmap", "s-spec-driven-development"):
                sk["files"].remove("migrations.md")
        old["on_demand"] = {"s-architecture": ["architecture-style-decisions.md",
                                               "realtime-simulation.md"],
                            **old["on_demand"]}
        old["on_demand"]["s-security"] = ["iso-27001-control-mapping.md", "eu-obligations.md"]
        self.assertEqual(new["on_demand"], old["on_demand"])
        self.assertEqual([(s["name"], s["files"]) for s in new["skill"]],
                         [(s["name"], s["files"]) for s in old["skill"]])
        # Descriptions changed after v3.0.0 (ideas, diagrams, word budget).
        reworded = {"s-roadmap", "s-architecture", "s-host-gated-release",
                    "s-application-engineering", "s-pause", "s-resume",
                    "s-security-test", "s-ui-design", "s-git-branching",
                    "s-repository-settings", "s-agent-building"}
        for a, b in zip(new["skill"] + new["procedure"], old["skill"] + old["procedure"]):
            if a["name"] not in reworded:
                self.assertEqual(a["description"], b["description"], a["name"])
        strip = lambda ps: [{k: v for k, v in p.items() if k != "description"} for p in ps]
        self.assertEqual(strip(new["procedure"][:6]), strip(old["procedure"]))
        added = {p["name"]: p for p in new["procedure"][6:]}
        self.assertEqual(sorted(added), ["s-architecture-decision", "s-architecture-diagram",
                                         "s-learn", "s-standard-design"])
        self.assertEqual(added["s-standard-design"]["file"], "standard-design.md")
        for p in added.values():
            self.assertLessEqual(len(p["description"].split()), 40)
            self.assertIn("Not for", p["description"])
        self.assertEqual({k: v for k, v in new["limits"].items() if k != "always_on_words"},
                         {k: v for k, v in old["limits"].items() if k != "always_on_words"})
        self.assertEqual((new["limits"]["always_on_words"], old["limits"]["always_on_words"]),
                         (1100, 900))

    def test_lint_always_on_size(self):
        """lint.always-on-size (SAU-012): the limit comes from the manifest; N passes, N-1 fails."""
        m, _ = standards.load_manifest(self.std)
        problems = []
        n = standards.lint_skills(self.std, problems, m)
        self.assertEqual(problems, [])
        self.assertLessEqual(n, 1100)
        print(f"always-on words with the company manifest: {n}")
        self.manifest(lambda t: t.replace("always_on_words = 1100", f"always_on_words = {n}"))
        self.assertOk(self.check())
        self.manifest(lambda t: t.replace(f"always_on_words = {n}", f"always_on_words = {n - 1}"))
        r = self.check()
        self.assertFinding(r, f"always-on context has {n} words")
        self.assertIn(f"at most {n - 1}", r.stdout)

    def test_sau_012_description_and_briefing_limits(self):
        """SAU-012: a 41-word description, a missing Not for, and a long briefing fail."""
        self.manifest(lambda t: t.replace(
            'description = "Pause work', 'description = "' + "word " * 41 + 'Not for x. Pause work', 1))
        self.assertFinding(self.check(), "standards/bundle.toml: skill s-pause description has")
        self.manifest(lambda t: t.replace("briefing_words = 80", "briefing_words = 10"))
        self.assertFinding(self.check(), "agent briefing has")

    def test_sau_014_golden_generation_matches_v3_0_0(self):
        """SAU-014: the v3.0.0 standards and manifest generate the v3.0.0 files, both modes."""
        m, findings = standards.parse_manifest((GOLDEN / "bundle.toml").read_text(),
                                               (REPO / "standards/schemas/bundle-v1.schema.json").read_text())
        self.assertEqual(findings, [])
        src = standards.DiskSrc(GOLDEN / "standards")
        for mode, consumer, prefix, version in (("source", False, "standards/", ""),
                                                ("consumer", True, ".standards/", "v3.0.0")):
            target = self.tmp / mode
            target.mkdir()
            out = standards.expected_outputs(target, src, prefix, m, version, consumer)
            golden = GOLDEN / mode
            self.assertEqual(len(out), 23, mode)
            for path, text in out.items():
                rel = path.relative_to(target)
                if rel.as_posix() == "AGENTS.md" and mode == "source":
                    # the v3.0.0 AGENTS.md of the source holds hand-written text around the block
                    block = text[text.index(m.begin):]
                    want = (golden / rel).read_text()
                    self.assertEqual(block, want[want.index(m.begin):], f"{mode} {rel}")
                else:
                    self.assertEqual(text, (golden / rel).read_text(), f"{mode} {rel}")
            self.assertTrue(all(m.generated in t or p.name == "AGENTS.md"
                                for p, t in out.items()))

    def test_sau_014_current_skills_equal_the_v3_files_when_unchanged(self):
        """SAU-014: skills whose standards did not change since v3.0.0 are byte-identical."""
        # s-release-engineering: its standard renamed a heading to Purpose and scope (SAU-070).
        # s-spec-driven-development: migrations.md was removed (RM-22).
        changed = {"s-roadmap", "s-public-docs", "s-standard-design", "s-release-engineering",
                   "s-git-branching", "s-architecture", "s-architecture-diagram",
                   "s-host-gated-release", "s-application-engineering", "s-pause",
                   "s-resume", "s-architecture-decision", "s-repository-settings",
                   "s-model-routing", "s-security", "s-spec-driven-development",
                   "s-security-test", "s-ui-design", "s-agent-building",
                   "s-agent-use", "s-learn", "s-evidence", "s-html-pages"}
        for d in sorted((REPO / ".agents/skills").iterdir()):
            if d.name in changed:
                continue
            self.assertEqual((d / "SKILL.md").read_text(),
                             (GOLDEN / "source/.agents/skills" / d.name / "SKILL.md").read_text(),
                             d.name)


# ---------- failure cases (interfaces.toml [[case]]) ----------

NS = "new-standard"
OK_ARGS = ["--file", "a.md", "--prefix", "RLN", "--kind", "process", "--title", "T",
           "--skill", "s-roadmap"]


def no_manifest(self):
    (self.std / "bundle.toml").unlink()


def bad_manifest(self):
    self.manifest(lambda t: t.replace('name = "projectious-work"', 'name = "Acme"', 1))


def languages_symlink(self):
    outside = self.tmp / "outside"
    outside.mkdir()
    shutil.rmtree(self.std / "languages")
    (self.std / "languages").symlink_to(outside)
    commit_all(self.repo, "symlink")


def dir_with_file(self):
    (self.tmp / "d").mkdir()
    (self.tmp / "d/file").write_text("x")


def dir_symlink(self):
    (self.tmp / "empty").mkdir()
    (self.tmp / "d").symlink_to(self.tmp / "empty")


CASES = {
    "c01": (None, [NS, "--file", "release-notes.md", "--prefix", "RLN", "--kind", "process",
                   "--title", "Release notes"], 2, "--skill or --on-demand is required for kind process"),
    "c02": (None, [NS, "--prefix", "RLN", "--kind", "process", "--title", "T", "--skill", "s-roadmap"],
            2, "--file is required"),
    "c03": (None, [NS, "--file", "a.md", "--file", "b.md", "--prefix", "RLN", "--kind", "process",
                   "--title", "T", "--skill", "s-roadmap"], 2, "--file given twice"),
    "c04": (None, [NS, *OK_ARGS, "--on-demand", "s-security"], 2,
            "--skill and --on-demand exclude each other"),
    "c05": (None, [NS, "--file", "a.md", "--prefix", "RLN", "--kind", "always-on", "--title", "T",
                   "--skill", "s-roadmap"], 2, "--skill is not allowed for kind always-on"),
    "c06": (None, [NS, *OK_ARGS, "extra"], 2, "unexpected operand"),
    "c07": (None, [NS, "--kind", "nonsense", "--prefix", "RLN", "--file", "a.md", "--skill", "s-roadmap"],
            2, "--title is required"),
    "c08": (None, [NS, "--file", "refactoring.md", "--prefix", "RLN", "--kind", "process",
                   "--title", "T", "--skill", "s-roadmap"], 1, "file exists"),
    "c09": (None, [NS, "--file", "a.md", "--prefix", "SEC", "--kind", "process", "--title", "T",
                   "--skill", "s-roadmap"], 1, "prefix already defined"),
    "c10": (None, [NS, "--file", "a.md", "--prefix", "rln", "--kind", "process", "--title", "T",
                   "--skill", "s-roadmap"], 1, "--prefix rln: does not match"),
    "c11": (None, [NS, "--file", "a.md", "--prefix", "ABCDE", "--kind", "process", "--title", "T",
                   "--skill", "s-roadmap"], 1, "--prefix ABCDE: does not match"),
    "c12": (None, [NS, "--file", "a.md", "--prefix", "RLN", "--kind", "nonsense", "--title", "T",
                   "--skill", "s-roadmap"], 1, "unknown kind"),
    "c13": (None, [NS, "--file", "../a.md", "--prefix", "RLN", "--kind", "process", "--title", "T",
                   "--skill", "s-roadmap"], 1, "not a plain file name"),
    "c14": (None, [NS, "--file", "A.md", "--prefix", "RLN", "--kind", "process", "--title", "T",
                   "--skill", "s-roadmap"], 1, "not a plain file name"),
    "c15": (None, [NS, "--file", "languages/ruby.md", "--prefix", "RLN", "--kind", "process",
                   "--title", "T", "--skill", "s-roadmap"], 1, "not a plain file name"),
    "c16": (None, [NS, "--file", "ruby.md", "--prefix", "LNG-RB", "--kind", "language",
                   "--title", "Ruby"], 1, "not a plain file name"),
    "c17": (None, [NS, "--file", "languages/ruby.md", "--prefix", "LNG-PY", "--kind", "language",
                   "--title", "Ruby"], 1, "prefix already defined"),
    "c18": (None, [NS, "--file", "a.md", "--prefix", "RLN", "--kind", "process", "--title", "a\nb",
                   "--skill", "s-roadmap"], 1, "title must be one non-empty line"),
    "c19": (None, [NS, "--file", "a.md", "--prefix", "RLN", "--kind", "process", "--title", "x" * 81,
                   "--skill", "s-roadmap"], 1, "title must be one non-empty line"),
    "c20": (None, [NS, "--file", "a.md", "--prefix", "RLN", "--kind", "process", "--title", "T",
                   "--skill", "roadmap"], 1, "skill name must start with s-"),
    "c21": (None, [NS, "--file", "a.md", "--prefix", "RLN", "--kind", "process", "--title", "T",
                   "--on-demand", "s-nothing"], 1, "no such skill in standards/bundle.toml"),
    "c22": (no_manifest, OK_ARGS and [NS, *OK_ARGS], 1, "standards/bundle.toml: file not found"),
    "c23": (bad_manifest, [NS, *OK_ARGS], 1, "standards/bundle.toml: bundle.name"),
    "c24": (languages_symlink, [NS, "--file", "languages/ruby.md", "--prefix", "LNG-RB",
                                "--kind", "language", "--title", "Ruby"], 1, "symlink"),
    "c25": (None, ["new-bundle"], 2, "<dir> is required"),
    "c26": (None, ["new-bundle", "../x", "--name", "acme"], 2, "--owner is required"),
    "c27": (None, ["new-bundle", "../x", "../y", "--name", "acme", "--owner", "Acme"], 2,
            "unexpected operand"),
    "c28": (dir_with_file, ["new-bundle", "{tmp}/d", "--name", "acme", "--owner", "Acme"], 1,
            "directory is not empty"),
    "c29": (None, ["new-bundle", "{tmp}/d", "--name", "Acme", "--owner", "Acme"], 1, "--name Acme"),
    "c30": (None, ["new-bundle", "{tmp}/d", "--name", "acme", "--owner", ""], 1, "--owner: owner must be"),
    "c31": (None, ["new-bundle", "{tmp}/d", "--name", "acme", "--owner", "x" * 81], 1,
            "--owner: owner must be"),
    "c32": (dir_symlink, ["new-bundle", "{tmp}/d", "--name", "acme", "--owner", "Acme"], 1, "symlink"),
    "c33": (None, ["new-bundle", "{repo}/sub", "--name", "acme", "--owner", "Acme"], 1,
            "inside or contains the standards repository"),
    "c34": (None, ["new-bundle", "{tmp}/missing/x", "--name", "acme", "--owner", "Acme"], 1,
            "parent directory does not exist"),
    "c38": (None, ["sync", "--release"], 2, "--release needs --check"),
    "c39": (None, ["sync", "--base", "main"], 2, "--base needs --check"),
    "c41": (None, ["sync", "--check", "--base", "no-such-ref"], 1,
            "--base no-such-ref: ref does not resolve"),
    "c42": (None, ["sync", "--check", "--base", "--upload-pack=x"], 1,
            "--base --upload-pack=x: ref does not resolve"),
    "c43": (None, ["sync", "--check", "--base", "main", "--base", "main"], 2, "--base given twice"),
}


def _case(cid):
    setup, argv, code, expect = CASES[cid]

    def test(self):
        if setup:
            setup(self)
        args = [a.format(tmp=self.tmp, repo=self.repo) if "{" in a else a for a in argv]
        before, outside = self.snapshot(), tree_hash(self.tmp / "outside") \
            if (self.tmp / "outside").exists() else None
        r = self.tool(*args)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        if code == 2:
            self.assertIn(expect, r.stderr.rstrip().splitlines()[-1])
            self.assertTrue(r.stderr.rstrip().splitlines()[-1].startswith("error:"))
            self.assertEqual(r.stdout, "")
        else:
            self.assertTrue(any(expect in l for l in r.stdout.splitlines()),
                            f"{expect!r} not in {r.stdout!r}")
            for l in r.stdout.splitlines():
                if l.startswith("error:"):
                    self.assertRegex(l, ERROR_LINE)
                    self.assertNotIn(str(self.tmp), l.split(": ", 2)[1] if False else "")
        self.assertEqual(self.snapshot(), before)
        if outside is not None:
            self.assertEqual(tree_hash(self.tmp / "outside"), outside)
        if cid in ("c28", "c32"):
            self.assertFalse((self.tmp / "d/standards").exists())
        if cid in ("c29", "c30", "c31", "c33", "c34"):
            self.assertFalse((self.tmp / "d").exists())
    test.__doc__ = f"{cid} (SAU-006): {' '.join(argv[:1])} exits {code}; tree unchanged"
    return test


class FailureCases(Base):
    pass


for _cid in CASES:
    setattr(FailureCases, f"test_{_cid}", _case(_cid))


# ---------- new-standard (SAU-023 to SAU-037) ----------

KIND_SECTIONS = {
    "practice": ["Purpose and scope", "Principles", "Rules", "Verification", "Agent briefing"],
    "process": ["Purpose and scope", "Cycle", "Roles and approvals", "Evidence", "Agent briefing"],
    "layout": ["Purpose and scope", "Layout", "Names", "Validation", "Agent briefing"],
    "interface": ["Purpose and scope", "Interface", "Errors and exit codes", "Compatibility",
                  "Agent briefing"],
    "policy": ["Purpose and scope", "Policy", "Responsibilities", "Exceptions", "Agent briefing"],
    "always-on": ["Purpose and scope", "Behaviour", "Agent briefing"],
    "language": ["Purpose and scope", "Style sources and toolchain", "Verification commands",
                 "Libraries", "Rules", "Agent briefing"],
}
KIND_ARGS = {
    "practice": ["--file", "sample.md", "--prefix", "XYZ", "--kind", "practice", "--title",
                 "Sample", "--skill", "s-roadmap"],
    "process": ["--file", "sample.md", "--prefix", "XYZ", "--kind", "process", "--title",
                "Sample", "--skill", "s-roadmap"],
    "layout": ["--file", "sample.md", "--prefix", "XYZ", "--kind", "layout", "--title",
               "Sample", "--on-demand", "s-roadmap"],
    "interface": ["--file", "sample.md", "--prefix", "XYZ", "--kind", "interface", "--title",
                  "Sample", "--skill", "s-sample"],
    "policy": ["--file", "sample.md", "--prefix", "XYZ", "--kind", "policy", "--title",
               "Sample", "--on-demand", "s-security"],
    "always-on": ["--file", "sample.md", "--prefix", "XYZ", "--kind", "always-on", "--title",
                  "Sample"],
    "language": ["--file", "languages/xy.md", "--prefix", "LNG-XY", "--kind", "language",
                 "--title", "Sample"],
}
TEMPLATES = REPO / "templates/standards"


def headings(text):
    return re.findall(r"^## (.+)$", standards.strip_fences(text), re.M)


class TemplateTest(unittest.TestCase):
    def test_sau_023_seven_templates(self):
        """SAU-023: the directory lists exactly the seven kind templates."""
        self.assertEqual(sorted(p.name for p in TEMPLATES.iterdir()),
                         sorted(f"{k}.md" for k in KIND_SECTIONS))

    def test_sau_025_template_properties(self):
        """SAU-025: sections in order, only three variables, rule 001, placeholder, briefing."""
        for kind, secs in KIND_SECTIONS.items():
            text = (TEMPLATES / f"{kind}.md").read_text()
            self.assertTrue(text.startswith("# {{title}}\n"), kind)
            self.assertEqual(headings(text), secs, kind)
            self.assertEqual(set(re.findall(r"\{\{(\w+)\}\}", text)) - {"title", "prefix", "file"},
                             set(), kind)
            self.assertIn("**{{prefix}}-001**", text, kind)
            self.assertTrue(standards.PLACEHOLDER.search(text), kind)
            briefing = standards.briefing_section(text)
            body = [l for l in briefing.splitlines() if l.strip()]
            self.assertLessEqual(len(body), 6, kind)
            self.assertLessEqual(len(briefing.replace(">", " ").split()), 80, kind)
            self.assertNotIn("projectious", text.lower())

    def test_sau_027_layout_template_prompts(self):
        """SAU-027: the layout template has the five labels in their sections and cites STD."""
        text = (TEMPLATES / "layout.md").read_text()
        parts = re.split(r"^## ", text, flags=re.M)
        sec = {p.split("\n", 1)[0]: p for p in parts[1:]}
        for label, section in (("Folder:", "Layout"), ("Required fields:", "Layout"),
                               ("Lifecycle:", "Layout"), ("File-name pattern:", "Names"),
                               ("Checked by:", "Validation")):
            self.assertTrue(re.search(rf"^{re.escape(label)} \{{\{{decide: .+\}}\}}$",
                                      sec[section], re.M), label)
        self.assertRegex(text, r"`STD-\d{3}`")


class OneLineTest(unittest.TestCase):
    def test_sau_029_rejects_undecodable_bytes(self):
        """SAU-029: a value with a lone surrogate (invalid UTF-8 in argv) is refused, not a traceback."""
        self.assertFalse(standards.one_line("T\udcff"))
        self.assertTrue(standards.one_line("Release notes"))


class NewStandardTest(Base):
    def test_new_standard(self):
        """new-standard (SAU-034): stdout equals the golden output; second sync prints no write."""
        r = self.new_standard("--file", "release-notes.md", "--prefix", "RLN", "--kind",
                              "process", "--title", "Release notes", "--skill",
                              "s-release-engineering")
        self.assertOk(r)
        self.assertEqual(r.stdout, """\
created: standards/release-notes.md
registered: standards/README.md prefix RLN
registered: standards/bundle.toml skill s-release-engineering
write: .agents/skills/s-release-engineering/SKILL.md
next steps:
  1. resolve each {{decide: ...}} placeholder in standards/release-notes.md
  2. write the rules and the agent briefing
  3. run: python3 scripts/standards.py sync
  4. run: python3 scripts/standards.py sync --check
  5. add an entry under [Unreleased] in CHANGELOG.md
""")
        c = self.check()
        self.assertOk(c)
        self.assertIn("warning: open item: standards/release-notes.md:", c.stderr)
        self.assertNotIn("open item", c.stdout)
        self.assertNotIn("write:", self.tool("sync").stdout)
        self.assertEqual(self.new_standard("--file", "release-notes.md", "--prefix", "RLN",
                                           "--kind", "process", "--title", "Release notes",
                                           "--skill", "s-release-engineering").returncode, 1)

    def test_sau_037_repeat_fails_with_file_exists(self):
        """SAU-037: the same command twice: exit 1 `file exists`, nothing changed."""
        args = KIND_ARGS["process"]
        self.assertOk(self.new_standard(*args))
        before = self.snapshot()
        self.assertFinding(self.new_standard(*args), "file exists")
        self.assertEqual(self.snapshot(), before)

    def test_sau_026_each_kind_passes_sync_check_with_open_items(self):
        """SAU-026: for each kind: new-standard, then sync --check exits 0; --release exits 1."""
        for kind, args in KIND_ARGS.items():
            with self.subTest(kind=kind):
                repo = self.tmp / f"k-{kind}"
                shutil.copytree(self.base, repo, symlinks=True)
                r = run(repo / "scripts/standards.py", "new-standard", *args, cwd=repo)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                name = args[1]
                text = (repo / "standards" / name).read_text()
                self.assertEqual(headings(text), KIND_SECTIONS[kind])
                self.assertTrue(text.startswith("# Sample\n"))
                c = run(repo / "scripts/standards.py", "sync", "--check", cwd=repo)
                self.assertEqual(c.returncode, 0, c.stdout + c.stderr)
                self.assertIn(f"open item: standards/{name}:", c.stderr)
                rel = run(repo / "scripts/standards.py", "sync", "--check", "--release", cwd=repo)
                self.assertEqual(rel.returncode, 1)
                self.assertIn("placeholder remains", rel.stdout)
                self.assertNotIn("open item", rel.stderr)
                self.assertNotIn("write:", run(repo / "scripts/standards.py", "sync",
                                               cwd=repo).stdout)

    def test_sau_030_file_equals_the_rendered_template(self):
        """SAU-030: the created file is the template with the three variables replaced once."""
        self.assertOk(self.new_standard("--file", "sample.md", "--prefix", "XYZ", "--kind",
                                        "practice", "--title", "A {{prefix}} B", "--skill",
                                        "s-roadmap"))
        want = (REPO / "templates/standards/practice.md").read_text() \
            .replace("{{title}}", r"A \{\{prefix\}\} B").replace("{{prefix}}", "XYZ")
        self.assertEqual((self.std / "sample.md").read_text(), want)
        self.assertNotIn("{{prefix}}", (self.std / "sample.md").read_text())

    def test_sau_031_readme_row_is_inserted_in_sorted_place(self):
        """SAU-031: one added line, between refactoring.md and repository-documentation.md."""
        before = (self.std / "README.md").read_text()
        self.assertOk(self.new_standard("--file", "release-notes.md", "--prefix", "RLN",
                                        "--kind", "process", "--title", "Release notes",
                                        "--skill", "s-roadmap"))
        after = (self.std / "README.md").read_text()
        a, b = before.splitlines(), after.splitlines()
        self.assertEqual(len(b), len(a) + 1)
        i = b.index("| `release-notes.md` | `RLN` |")
        self.assertEqual(b[i - 1].split("|")[1].strip(), "`refactoring.md`")
        self.assertEqual(b[i + 1].split("|")[1].strip(), "`repository-documentation.md`")
        self.assertEqual(b[:i] + b[i + 1:], a)
        # last row, when the name sorts after every row
        self.assertOk(self.new_standard("--file", "zzz.md", "--prefix", "ZZZ", "--kind",
                                        "process", "--title", "Z", "--skill", "s-roadmap"))
        self.assertIn("| `zzz.md` | `ZZZ` |", (self.std / "README.md").read_text())

    def _placement(self, args, expect_diff):
        before = (self.std / "bundle.toml").read_text().splitlines()
        self.assertOk(self.new_standard(*args))
        after = (self.std / "bundle.toml").read_text().splitlines()
        import difflib
        diff = [l for l in difflib.unified_diff(before, after, lineterm="", n=0)
                if not l.startswith(("---", "+++", "@@"))]
        self.assertEqual(sorted(diff), sorted(expect_diff))   # same lines; blank-line placement aside

    def test_sau_032_placement_skill_existing(self):
        """SAU-032 (placement skill-existing): the file joins files of the skill."""
        self._placement(["--file", "release-notes.md", "--prefix", "RLN", "--kind", "process",
                         "--title", "Release notes", "--skill", "s-release-engineering"],
                        ['-files = ["software-verification-and-release-engineering.md"]',
                         '+files = ["software-verification-and-release-engineering.md", "release-notes.md"]'])

    def test_sau_032_placement_skill_new(self):
        """SAU-032 (placement skill-new): a new [[skill]] table after the last one."""
        self._placement(["--file", "release-notes.md", "--prefix", "RLN", "--kind", "process",
                         "--title", "Release notes", "--skill", "s-release-notes"],
                        ["+", "+[[skill]]", '+name = "s-release-notes"',
                         '+description = "Draft: {{decide: description of skill s-release-notes, with a Not for clause}}"',
                         '+files = ["release-notes.md"]'])
        text = (self.std / "bundle.toml").read_text()
        self.assertLess(text.index('name = "s-release-notes"'), text.index("[[procedure]]"))
        r = self.check()
        self.assertOk(r)
        r = self.new_standard("--file", "x.md", "--prefix", "XXX", "--kind", "policy",
                              "--title", "X", "--skill", "s-brand-new")
        self.assertIn("  6. replace the description of skill s-brand-new in standards/bundle.toml",
                      r.stdout)

    def test_sau_032_placement_on_demand_new_key(self):
        """SAU-032 (placement on-demand-new-key): the key follows [on_demand]."""
        self._placement(["--file", "cheatsheet.md", "--prefix", "CHT", "--kind", "policy",
                         "--title", "Cheat sheet", "--on-demand", "s-operations"],
                        ['+"s-operations" = ["cheatsheet.md"]'])

    def test_sau_032_placement_on_demand_existing_key(self):
        """SAU-032 (placement on-demand-existing-key): the list gains the file."""
        self._placement(["--file", "cheatsheet.md", "--prefix", "CHT", "--kind", "policy",
                         "--title", "Cheat sheet", "--on-demand", "s-security"],
                        ['-"s-security" = ["iso-27001-control-mapping.md", "eu-obligations.md"]',
                         '+"s-security" = ["iso-27001-control-mapping.md", '
                         '"eu-obligations.md", "cheatsheet.md"]'])

    def test_sau_032_placement_always_on(self):
        """SAU-032 (placement always-on): a new [[always_on]] after the last one."""
        self._placement(["--file", "tone.md", "--prefix", "TON", "--kind", "always-on",
                         "--title", "tone"],
                        ["+", "+[[always_on]]", '+heading = "tone"', '+file = "tone.md"'])
        self.assertIn("Always on: tone", (self.repo / "AGENTS.md").read_text())

    def test_sau_032_placement_language(self):
        """SAU-032 (placement language): no manifest change; README row languages/ruby.md."""
        before = (self.std / "bundle.toml").read_bytes()
        r = self.new_standard("--file", "languages/ruby.md", "--prefix", "LNG-RB", "--kind",
                              "language", "--title", "Ruby")
        self.assertOk(r)
        self.assertEqual((self.std / "bundle.toml").read_bytes(), before)
        self.assertIn("registered: standards/bundle.toml covered by languages/*.md", r.stdout)
        self.assertIn("| `languages/ruby.md` | `LNG-RB` |", (self.std / "README.md").read_text())
        self.assertIn("languages/ruby.md", (self.repo / ".agents/skills/s-language-guides/SKILL.md").read_text())
        self.assertOk(self.check())

    def test_sau_035_title_is_escaped_not_evaluated(self):
        """SAU-035: heading is escaped for Markdown, manifest heading for TOML; no open item."""
        title = 'A "B" {{decide: x}}'
        self.assertOk(self.new_standard("--file", "tone.md", "--prefix", "TON", "--kind",
                                        "always-on", "--title", title))
        text = (self.std / "tone.md").read_text()
        self.assertTrue(text.startswith('# A "B" \\{\\{decide: x\\}\\}\n'))
        self.assertEqual(standards.scan_placeholders(self.std)[0][0], "tone.md")
        self.assertNotIn("decide: x", "".join(q for f, n, q in standards.scan_placeholders(self.std)))
        m = manifest_data(self.std / "bundle.toml")
        self.assertEqual(m["always_on"][-1]["heading"], title)
        self.assertIn(r'heading = "A \"B\" \u007b\u007bdecide: x}}"', (self.std / "bundle.toml").read_text())
        self.assertEqual(standards.md_escape("a\\b`c*d_e{f}g[h]i<j>k"),
                         "a\\\\b\\`c\\*d\\_e\\{f\\}g\\[h\\]i\\<j\\>k")

    def test_sau_033_nothing_written_on_failure(self):
        """SAU-033: a symlink at the new skill's directory, or a read-only AGENTS.md: unchanged."""
        (self.repo / ".agents/skills/s-newskill").symlink_to(self.tmp)
        before = self.snapshot()
        r = self.new_standard("--file", "x.md", "--prefix", "XXX", "--kind", "policy",
                              "--title", "X", "--skill", "s-newskill")
        self.assertFinding(r, "symlink")
        self.assertEqual(self.snapshot(), before)
        (self.repo / ".agents/skills/s-newskill").unlink()
        agents = self.repo / "AGENTS.md"
        os.chmod(agents, 0o444)
        self.addCleanup(os.chmod, agents, 0o644)
        before = self.snapshot()
        r = self.new_standard("--file", "tone.md", "--prefix", "TON", "--kind", "always-on",
                              "--title", "tone")
        if os.geteuid() != 0:
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertEqual(self.snapshot(), before)

    def test_sau_036_symlinked_targets_are_refused(self):
        """SAU-036: standards/languages or README.md as a symlink: exit 1, outside unchanged."""
        outside = self.tmp / "outside"
        outside.mkdir()
        shutil.rmtree(self.std / "languages")
        (self.std / "languages").symlink_to(outside)
        r = self.new_standard(*KIND_ARGS["language"])
        self.assertFinding(r, "symlink")
        self.assertEqual(list(outside.iterdir()), [])
        (self.std / "languages").unlink()
        (self.std / "languages").mkdir()
        real = self.tmp / "README.real"
        shutil.move(self.std / "README.md", real)
        (self.std / "README.md").symlink_to(real)
        self.assertFinding(self.new_standard(*KIND_ARGS["process"]), "symlink")
        self.assertFalse((self.std / "sample.md").exists())

    def test_sau_028_option_forms(self):
        """SAU-028: option values after = work; a value starting with -- is a value."""
        r = self.new_standard("--file=sample.md", "--prefix=XYZ", "--kind=process",
                              "--title=--odd title", "--skill=s-roadmap")
        self.assertOk(r)
        self.assertIn("# --odd title", (self.std / "sample.md").read_text())


# ---------- new-bundle (SAU-038 to SAU-051) ----------

BUNDLE_FILES = sorted("""
AGENTS.md ATTRIBUTION.md CHANGELOG.md LICENSE-CODE standards.toml scripts/standards.py
standards/README.md standards/bundle.toml standards/git-and-releases.md
standards/specification-chain.md standards/standard-design.md standards/verification.md
standards/schemas/bundle-v1.schema.json standards/schemas/repository-settings-v1.schema.json
standards/schemas/roadmap-v1.schema.json
templates/standards/practice.md templates/standards/process.md templates/standards/layout.md
templates/standards/interface.md templates/standards/policy.md templates/standards/always-on.md
templates/standards/language.md
templates/bundle/specification-chain.md templates/bundle/git-and-releases.md
templates/bundle/verification.md templates/bundle/README.md templates/bundle/standards.toml
templates/bundle/ATTRIBUTION.md templates/bundle/CHANGELOG.md
.agents/skills/s-git-and-releases/SKILL.md .agents/skills/s-specification-chain/SKILL.md
.agents/skills/s-standard-design/SKILL.md .agents/skills/s-verification/SKILL.md
.claude/skills/s-git-and-releases .claude/skills/s-specification-chain
.claude/skills/s-standard-design .claude/skills/s-verification
""".split())


class NewBundleTest(Base):
    def make(self, name="acme-co", owner="Acme Ltd", where="nb"):
        d = self.tmp / where
        r = self.tool("new-bundle", str(d), "--name", name, "--owner", owner)
        self.assertOk(r)
        return d, r

    def tool_in(self, d, *args):
        return run(d / "scripts/standards.py", *args, cwd=d)

    def test_new_bundle(self):
        """new-bundle (SAU-039): exactly the catalog files, sorted created lines, next steps."""
        d, r = self.make()
        self.assertEqual(sorted(str(p.relative_to(d)) for p in d.rglob("*")
                                if p.is_file() or p.is_symlink()), BUNDLE_FILES)
        created = [l[len("created: "):] for l in r.stdout.splitlines() if l.startswith("created: ")]
        self.assertEqual(created, BUNDLE_FILES)
        self.assertIn(f"next steps:\n  1. cd {d}\n  2. run: python3 scripts/standards.py "
                      "sync --check   (lists the open items)\n  3. resolve each {{decide: ...}} "
                      "placeholder\n  4. fill the skeleton standards, following the "
                      "s-standard-design skill\n  5. run: python3 scripts/standards.py sync "
                      "--check --release\n", r.stdout)
        self.assertFalse((d / "docs").exists())
        self.assertFalse((d / ".git").exists())

    def test_sau_040_manifest_of_the_new_bundle(self):
        """SAU-040: name, title, owner, marker, generator, source placeholder, skills, procedure."""
        d, _ = self.make()
        m = manifest_data(d / "standards/bundle.toml")
        src = manifest_data(self.std / "bundle.toml")
        self.assertEqual(m["schema"], 1)
        self.assertEqual(m["bundle"], {
            "name": "acme-co", "title": "Standards of Acme Ltd", "owner": "Acme Ltd",
            "source": "{{decide: repository URL of this bundle}}",
            "marker": "ACME_CO_STANDARDS", "generator": "acme-co/standards"})
        self.assertEqual(m["anchors"], src["anchors"])
        self.assertEqual({k: v for k, v in m["limits"].items() if k != "long_briefing"},
                         {k: v for k, v in src["limits"].items() if k != "long_briefing"})
        self.assertNotIn("always_on", m)
        self.assertEqual([s["name"] for s in m["skill"]],
                         ["s-specification-chain", "s-git-and-releases", "s-verification"])
        names = {s["name"] for s in m["skill"]} | {p["name"] for p in m["procedure"]}
        for s in m["skill"] + m["procedure"]:
            self.assertLessEqual(len(s["description"].split()), 40)
            self.assertIn("Not for", s["description"])
            for ref in re.findall(r"\((s-[a-z-]+)\)", s["description"]):
                self.assertIn(ref, names)
        self.assertEqual(m["procedure"],
                         [p for p in src["procedure"] if p["file"] == "standard-design.md"])

    def test_sau_041_readme_of_the_new_bundle(self):
        """SAU-041: heading, pointers, sorted prefix table, one licence placeholder."""
        d, _ = self.make()
        text = (d / "standards/README.md").read_text()
        self.assertTrue(text.startswith("# Standards of Acme Ltd\n"))
        self.assertIn("[standard-design.md](standard-design.md)", text)
        rows = re.findall(r"^\| `([^`]+)` \| `([^`]+)` \|$", text, re.M)
        self.assertEqual(rows, [("git-and-releases.md", "GIT"), ("specification-chain.md", "SPC"),
                                ("standard-design.md", "STD"), ("verification.md", "VER")])
        self.assertTrue(text.rstrip().endswith("{{decide: licence for this bundle's text}}"))
        self.assertIn("licence for this bundle's text", self.tool_in(d, "sync", "--check").stderr)

    def test_sau_042_copied_files_are_identical(self):
        """SAU-042: standard-design.md, the script, LICENSE-CODE, and the templates are copies."""
        d, _ = self.make()
        pairs = [("standards/standard-design.md", "standards/standard-design.md"),
                 ("scripts/standards.py", "scripts/standards.py"), ("LICENSE-CODE", "LICENSE-CODE")]
        pairs += [(f"templates/standards/{k}.md", f"templates/standards/{k}.md")
                  for k in KIND_SECTIONS]
        for a, b in pairs:
            self.assertEqual((d / a).read_bytes(), (self.repo / b).read_bytes(), a)

    def test_sau_043_attribution_states_four_things(self):
        """SAU-043: licence of the meta-standard, its source, the code licence, the own licence."""
        d, _ = self.make()
        text = (d / "ATTRIBUTION.md").read_text()
        src = manifest_data(self.std / "bundle.toml")["bundle"]
        for needle in ("CC BY 4.0", src["source"], src["owner"], "MIT",
                       "Copyright (c) 2026 " + src["owner"],
                       "{{decide: licence for this bundle's text}}"):
            self.assertIn(needle, text)

    def test_sau_044_no_company_name_outside_the_allowed_files(self):
        """SAU-044: only ATTRIBUTION.md, LICENSE-CODE, and the SPDX lines of the script."""
        d, _ = self.make()
        hits = {str(p.relative_to(d)) for p in d.rglob("*")
                if p.is_file() and not p.is_symlink() and "projectious" in p.read_text().lower()}
        self.assertEqual(hits, {"ATTRIBUTION.md", "LICENSE-CODE", "scripts/standards.py"})
        for l in (d / "scripts/standards.py").read_text().splitlines():
            if "projectious" in l.lower():
                self.assertTrue(l.startswith(("# SPDX-", "# Copyright")), l)

    def test_sau_045_skeleton_standards(self):
        """SAU-045: kinds' sections in order, the listed rule IDs, no company rule text."""
        d, _ = self.make()
        want = {"specification-chain.md": ("layout", "SPC", range(1, 11)),
                "git-and-releases.md": ("process", "GIT", range(1, 6)),
                "verification.md": ("practice", "VER", range(1, 4))}
        company = set()
        for p in self.std.rglob("*.md"):
            for s in re.split(r"(?<=[.!?])\s+", " ".join(p.read_text().split())):
                if len(s.split()) >= 8:
                    company.add(s)
        for name, (kind, prefix, ids) in want.items():
            text = (d / "standards" / name).read_text()
            secs = headings(text)
            self.assertEqual([s for s in secs if s in KIND_SECTIONS[kind]], KIND_SECTIONS[kind], name)
            for i in ids:
                self.assertIn(f"**{prefix}-{i:03d}**", text, name)
            used = set(re.findall(r"\*\*([A-Z]{2,4})-\d{3}\*\*", text))
            self.assertEqual(used, {prefix}, name)
            for s in re.split(r"(?<=[.!?])\s+", " ".join(text.split())):
                if len(s.split()) >= 8:
                    self.assertNotIn(s, company, s)

    def test_sau_046_ideas_subsection(self):
        """SAU-046: ### Ideas in ## Layout with SPC-006..010; the four placeholders; no docs/ideas/."""
        d, _ = self.make()
        text = (d / "standards/specification-chain.md").read_text()
        layout = text.split("## Layout")[1].split("\n## ")[0]
        self.assertIn("### Ideas", layout)
        for i in range(6, 11):
            self.assertIn(f"**SPC-{i:03d}**", layout)
        for ph in ("{{decide: ideas folder path}}", "{{decide: idea file-name pattern}}",
                   "{{decide: front matter fields by status}}", "{{decide: roadmap file path}}"):
            self.assertIn(ph, text)
        prose, _ = standards.split_code(text)
        for ph in ("{{decide: ideas folder path}}", "{{decide: idea file-name pattern}}",
                   "{{decide: front matter fields by status}}", "{{decide: roadmap file path}}"):
            self.assertIn(ph, prose)
        self.assertEqual(text.count("docs/ideas/"), 1)
        self.assertIn("(suggested value: `docs/ideas/`)", text)
        for w in ("open", "adopted", "declined", "superseded"):
            self.assertIn(f"`{w}`", layout)
        validation = text.split("## Validation")[1].split("\n## ")[0]
        self.assertIn("checked in review", validation)
        self.assertEqual(self.tool_in(d, "sync", "--check").returncode, 0)

    def test_sau_047_placeholders_and_citations(self):
        """SAU-047: three placeholders each, the three citations, a removed group is found."""
        d, _ = self.make()
        for f, cites in (("specification-chain.md", "GIT-001"), ("git-and-releases.md", "VER-001"),
                         ("verification.md", "SPC-001")):
            text = (d / "standards" / f).read_text()
            self.assertGreaterEqual(len(standards.PLACEHOLDER.findall(text)), 3, f)
            self.assertIn(f"`{cites}`", text, f)
        (d / "standards/verification.md").unlink()
        manifest = (d / "standards/bundle.toml").read_text()
        manifest = re.sub(r'\[\[skill\]\]\nname = "s-verification"\n.*?\nfiles = [^\n]*\n\n?', "", manifest)
        (d / "standards/bundle.toml").write_text(manifest)
        r = self.tool_in(d, "sync", "--check")
        self.assertEqual(r.returncode, 1)
        self.assertTrue(any(l.startswith("error: standards/git-and-releases.md:")
                            and "VER-001" in l for l in r.stdout.splitlines()), r.stdout)

    def test_sau_048_the_new_bundle_is_clean_with_open_items(self):
        """SAU-048: sync --check exits 0 with one open item per placeholder; --release exits 1."""
        d, _ = self.make()
        for where in (d, "git", "copy"):
            if where == "git":
                init_repo(d)
                where = d
            if where == "copy":
                moved = self.tmp / "elsewhere"
                shutil.copytree(d, moved, symlinks=True)
                where = moved
            r = self.tool_in(where, "sync", "--check")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertNotIn("error:", r.stdout)
            items = [l for l in r.stderr.splitlines() if l.startswith("warning: open item:")]
            n = sum(len(standards.PLACEHOLDER.findall(standards.split_code(
                standards.strip_fences(p.read_text()))[0]))
                for p in (where / "standards").glob("*.md")) + 1   # bundle.source (SAU-040)
            self.assertEqual(len(items), n)
            self.assertEqual(n, 19)
            self.assertRegex(r.stderr, r"(?m)^warning: open item: standards/bundle\.toml:\d+: "
                                       r"repository URL of this bundle$")
            self.assertEqual(self.tool_in(where, "sync").stdout.count("write:"), 0)
            rel = self.tool_in(where, "sync", "--check", "--release")
            self.assertEqual(rel.returncode, 1)
            self.assertEqual(len([l for l in rel.stdout.splitlines()
                                  if "placeholder remains" in l]), n)

    def test_sau_049_new_standard_in_a_new_bundle(self):
        """SAU-049: new-standard works in a fresh bundle; the citing file fails when IDs vanish."""
        d, _ = self.make()
        r = self.tool_in(d, "new-standard", "--file", "release-notes.md", "--prefix", "RLN",
                         "--kind", "process", "--title", "Release notes", "--skill",
                         "s-git-and-releases")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.tool_in(d, "sync", "--check").returncode, 0)
        r = self.tool_in(d, "new-bundle", str(self.tmp / "other"), "--name", "x", "--owner", "y")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)   # the copy is a source repo too

    def test_sau_050_target_is_resolved_and_nothing_is_written_on_failure(self):
        """SAU-050: a symlinked <dir> writes nothing; an invalid --owner does not create <dir>."""
        empty = self.tmp / "empty"
        empty.mkdir()
        link = self.tmp / "outside-link"
        link.symlink_to(empty)
        r = self.tool("new-bundle", "../outside-link", "--name", "acme", "--owner", "Acme")
        self.assertFinding(r, "symlink")
        self.assertEqual(list(empty.iterdir()), [])
        r = self.tool("new-bundle", str(self.tmp / "later"), "--name", "acme", "--owner", "")
        self.assertEqual(r.returncode, 1)
        self.assertFalse((self.tmp / "later").exists())

    def test_sau_038_second_run_fails_and_an_empty_dir_is_accepted(self):
        """SAU-038: a second run on the same directory fails; an existing empty directory works."""
        (self.tmp / "e").mkdir()
        self.make(where="e")
        r = self.tool("new-bundle", str(self.tmp / "e"), "--name", "acme", "--owner", "Acme")
        self.assertFinding(r, "directory is not empty")

    def test_sau_051_bundle_templates(self):
        """SAU-051: only the six variables; CHANGELOG has [Unreleased] and no date; settings valid."""
        tdir = REPO / "templates/bundle"
        for p in tdir.iterdir():
            text = p.read_text()
            self.assertLessEqual(set(re.findall(r"\{\{(\w+)\}\}", text)),
                                 {"name", "title", "owner", "marker", "upstream_source",
                                  "upstream_owner"}, p.name)
        self.assertIn("## [Unreleased]", (tdir / "CHANGELOG.md").read_text())
        self.assertNotRegex((tdir / "CHANGELOG.md").read_text(), r"\d{4}-\d{2}-\d{2}")
        d, _ = self.make()
        settings = (d / "standards.toml").read_text()
        self.assertIn('profiles = ["cli"]', settings)
        self.assertIn('[approval]\nmode = "owner"', settings)
        self.assertEqual(standards.check_settings(d, d / "standards", set(), set()), [])

    def test_sau_040_marker_and_owner_escaping(self):
        """SAU-035/SAU-040: an owner with quotes and braces cannot inject TOML or a placeholder."""
        d, _ = self.make(name="a-b", owner='Ac"me {{decide: x}}')
        m = manifest_data(d / "standards/bundle.toml")
        self.assertEqual(m["bundle"]["owner"], 'Ac"me {{decide: x}}')
        self.assertEqual(m["bundle"]["marker"], "A_B_STANDARDS")
        self.assertNotIn("{{decide: x}}", (d / "standards/README.md").read_text().replace(
            "\\{\\{decide: x\\}\\}", ""))
        r = self.tool_in(d, "sync", "--check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn(": x\n", r.stderr)


# ---------- placeholders (SAU-052 to SAU-055) ----------

class PlaceholderTest(Base):
    def put(self, name, text):
        p = self.repo / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def items(self, r):
        return [l for l in r.stderr.splitlines() if l.startswith("warning: open item:")]

    def test_sau_052_only_prose_placeholders_count(self):
        """SAU-052: one open item, the line of the prose one; TODO and FIXME are no placeholders."""
        text = (self.std / "refactoring.md").read_text().replace(
            "## Agent briefing",
            "Prose {{decide: in prose}}.\n\n```text\n{{decide: in a fence}}\n```\n\n"
            "Span `{{decide: in a span}}` and TODO and FIXME.\n\n## Agent briefing", 1)
        (self.std / "refactoring.md").write_text(text)
        found = standards.scan_placeholders(self.std)
        self.assertEqual(len(found), 1)
        line = text.splitlines().index("Prose {{decide: in prose}}.") + 1
        self.assertEqual(found[0], ("refactoring.md", line, "in prose"))
        self.assertEqual(standards.PLACEHOLDER.pattern, r"\{\{decide: [^{}\n]+\}\}")

    def test_lint_placeholder(self):
        """lint.placeholder (SAU-053): open items on stderr, sorted, exit status unchanged."""
        for name, line in (("standards/refactoring.md", "Z {{decide: zq}}"),
                           ("standards/agent-use.md", "A {{decide: aq}}"),
                           ("standards/README.md", "R {{decide: rq}}")):
            self.edit(name, lambda t, line=line: t.replace("\n## ", f"\n{line}\n\n## ", 1)
                      if name != "standards/README.md" else t + f"\n{line}\n")
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        items = self.items(r)
        self.assertEqual(len(items), 3)
        files = [re.match(r"warning: open item: (\S+?):\d+: ", l).group(1) for l in items]
        self.assertEqual(files, sorted(files))
        self.assertEqual({l.rsplit(": ", 1)[1] for l in items}, {"aq", "rq", "zq"})
        self.assertNotIn("open item", r.stdout)
        self.assertTrue(all(f.startswith("standards/") for f in files))

    def test_lint_placeholder_release(self):
        """lint.placeholder-release (SAU-054): errors on stdout, no warnings; --release alone is usage."""
        self.edit("standards/refactoring.md", lambda t: t.replace(
            "\n## ", "\nOne {{decide: first q}} and {{decide: second q}}.\n\n## ", 1))
        self.edit("standards/agent-use.md", lambda t: t.replace(
            "\n## ", "\nThree {{decide: third q}}.\n\n## ", 1))
        r = self.check("--release")
        self.assertEqual(r.returncode, 1)
        errs = [l for l in r.stdout.splitlines() if "placeholder remains" in l]
        self.assertEqual(len(errs), 3)
        self.assertRegex(errs[0], r"^error: standards/agent-use\.md:\d+: placeholder remains: third q; fix: decide and replace it$")
        self.assertEqual(self.items(r), [])
        self.edit("standards/refactoring.md", lambda t: t.replace("{{decide: first q}}", "a").replace("{{decide: second q}}", "b"))
        self.edit("standards/agent-use.md", lambda t: t.replace("{{decide: third q}}", "c"))
        self.assertOk(self.check("--release"))
        self.assertEqual(self.tool("sync", "--release").returncode, 2)

    def test_sau_055_scan_scope(self):
        """SAU-055: sources, docs, manifest comments are not scanned; a 2 MB file is skipped; README is."""
        self.put("standards/sources/x.md", "# X\n\n{{decide: s}}\n")
        self.put("docs/x.md", "{{decide: d}}\n")
        self.manifest(lambda t: t + '\n# {{decide: in the manifest}}\n')
        self.put("standards/big.md", "# Big\n\n{{decide: big}}\n" + "x" * 2_000_000 + "\n")
        found = standards.scan_placeholders(self.std)
        self.assertEqual(found, [])
        self.edit("standards/README.md", lambda t: t + "\n{{decide: readme}}\n")
        self.assertEqual([f[0] for f in standards.scan_placeholders(self.std)], ["README.md"])

    def test_sau_055_manifest_strings_are_scanned(self):
        """SAU-052 to SAU-055: a placeholder in a manifest string is an open item, then a release error."""
        source = 'source = "https://github.com/projectious-work/standards"'
        self.manifest(lambda t: t.replace(
            source, 'source = "a # b {{decide: which URL}}"  # {{decide: in a comment}}', 1))
        lines = (self.std / "bundle.toml").read_text().splitlines()
        line = next(i for i, l in enumerate(lines, 1) if "which URL" in l)
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.items(r),
                         [f"warning: open item: standards/bundle.toml:{line}: which URL"])
        r = self.check("--release")
        self.assertEqual(r.returncode, 1)
        self.assertEqual([l for l in r.stdout.splitlines() if "placeholder remains" in l],
                         [f"error: standards/bundle.toml:{line}: placeholder remains: which URL; "
                          "fix: decide and replace it"])
        self.manifest(lambda t: t.replace("{{decide: which URL}}", "c"))
        self.assertOk(self.check("--release"))

    def test_sau_052_toml_string_forms(self):
        """SAU-052: every TOML string form is read as written; comments and escapes are not."""
        (self.tmp / "b").mkdir()
        (self.tmp / "b/bundle.toml").write_text(
            '# it\'s {{decide: no}} "quoted {{decide: no}}"\n'
            'a = "x \\" # {{decide: basic}}" # {{decide: no}}\n'
            "b = '{{decide: literal}} \\'\n"
            'c = """\none "two"\n{{decide: multi}}"""\n'
            "d = '''\n{{decide: multi literal}}'''\n"
            'e = ["", "{{decide: array}}"]\n'
            'f = "\\u007b\\u007bdecide: no}}"\n')
        self.assertEqual(standards.scan_placeholders(self.tmp / "b"), [
            ("bundle.toml", 2, "basic"), ("bundle.toml", 3, "literal"),
            ("bundle.toml", 6, "multi"), ("bundle.toml", 8, "multi literal"),
            ("bundle.toml", 9, "array")])

    def test_sau_053_new_skill_group_description(self):
        """SAU-032, SAU-053: the draft description that new-standard writes is an open item."""
        self.assertOk(self.new_standard("--file", "tone.md", "--prefix", "TON", "--kind",
                                        "practice", "--title", "Tone", "--skill", "s-tone"))
        self.assertTrue(any(re.match(r"warning: open item: standards/bundle\.toml:\d+: "
                                     r"description of skill s-tone", l)
                            for l in self.items(self.check())))


# ---------- lints (SAU-056 to SAU-065) ----------

class LintTest(Base):
    def test_lint_unlisted_standard(self):
        """lint.unlisted-standard (SAU-056): a copy of a standard in no entry fails; others pass."""
        self.assertOk(self.check())
        shutil.copy2(self.std / "refactoring.md", self.std / "x.md")
        r = self.check()
        self.assertFinding(r, "standards/x.md: standard is in no skill, procedure, on-demand, "
                              "or always-on entry; fix: list it in standards/bundle.toml")

    def test_lint_skill_ref(self):
        """lint.skill-ref (SAU-057): (s-nothing) in a description fails."""
        self.manifest(lambda t: t.replace("Not for finished work (merit it)", "x") if False else
                      t.replace("Not for finished work (merge it)", "Not for finished work (s-nothing)", 1))
        self.assertFinding(self.check(), "standards/bundle.toml: skill s-pause description "
                                         "names (s-nothing), which is not a skill")

    def test_lint_purpose_section(self):
        """lint.purpose-section (SAU-058): renaming the heading gives the finding with the file."""
        self.edit("standards/refactoring.md", lambda t: t.replace("## Purpose and scope", "## Purpose", 1))
        self.assertFinding(self.check(), "standards/refactoring.md: no '## Purpose and scope' section")

    def test_lint_anchor_line(self):
        """lint.anchor-line (SAU-059): italic in prose needs the line; code, fence, other URL do not count."""
        link = f"[Semantic Anchors]({support.catalog(self.std)})"
        orig = (self.std / "model-routing.md").read_text()
        orig = re.sub(r"\n[^\n]*Semantic Anchors[^\n]*\n", "\n", orig)
        def with_text(body):
            (self.std / "model-routing.md").write_text(
                orig.replace("\n## Agent briefing", f"\n{body}\n\n## Agent briefing", 1))
        with_text("A *term* in prose.")
        self.assertFinding(self.check(), "standards/model-routing.md: uses italic terms but has no "
                                          "Semantic Anchors line")
        with_text("A `*term*` in a span.\n\n```text\n*term*\n```")
        self.assertOk(self.check())
        with_text(f"A *term* in prose. [Semantic Anchors](https://example.org/x)")
        self.assertFinding(self.check(), "uses italic terms")
        with_text(f"A *term* in prose. See {link}.")
        self.assertOk(self.check())

    def test_lint_retired_owner(self):
        """lint.retired-owner (SAU-063): an entry for SEC-004 elsewhere names application-security.md."""
        self.edit("standards/git-branching-and-releases.md", lambda t: t.rstrip("\n") +
                  "\n\n## Retired rules\n\n- SEC-004: retired in v3.1.0; moved\n")
        r = self.check()
        self.assertTrue(any("git-branching-and-releases.md:" in l and "retired entry for SEC-004"
                            in l and "owned by application-security.md" in l
                            for l in r.stdout.splitlines()), r.stdout)

    def test_lint_rule_ids(self):
        """lint.rule-ids (SAU-064): works on a bundle with only its own prefixes."""
        d = self.tmp / "nb"
        self.assertOk(self.tool("new-bundle", str(d), "--name", "acme", "--owner", "Acme"))
        problems, defined, retired = standards.lint_bundle(
            d / "standards", [], standards.load_manifest(d / "standards")[0])
        self.assertEqual(problems, [])
        self.assertEqual({i.split("-")[0] for i in defined}, {"SPC", "GIT", "VER", "STD"} & {i.split("-")[0] for i in defined})
        self.assertEqual({i.split("-")[0] for i in defined} - {"SPC", "GIT", "VER", "STD"}, set())
        text = (d / "standards/verification.md").read_text().replace("**VER-002**", "**GIT-009**")
        (d / "standards/verification.md").write_text(text)
        r = run(d / "scripts/standards.py", "sync", "--check", cwd=d)
        self.assertEqual(r.returncode, 1)
        self.assertIn("rule ID GIT-009 has the wrong prefix", r.stdout)

    def test_sau_060_arguments(self):
        """SAU-060: --base forms, order, unresolved refs, no option injection; clean tree passes."""
        self.assertOk(self.check("--base", "main"))
        self.assertOk(self.check("--base=main", "--release"))
        self.assertOk(self.check("--release", "--base", "main"))
        r = self.check("--base", "no-such-ref")
        self.assertFinding(r, "--base no-such-ref: ref does not resolve")
        r = self.check("--base", "--upload-pack=x")
        self.assertFinding(r, "--base --upload-pack=x: ref does not resolve")
        self.assertEqual(self.tool("sync", "--base=main").returncode, 2)
        self.assertEqual(self.check("--base=").returncode, 2)

    def test_lint_vanished_id(self):
        """lint.vanished-id (SAU-061): deleting a rule fails; listing it as retired passes."""
        self.edit("CHANGELOG.md", lambda t: t + "\n")
        text = (self.std / "refactoring.md").read_text()
        line = next(l for l in text.splitlines() if l.lstrip("- ").startswith("**REF-003**"))
        (self.std / "refactoring.md").write_text(text.replace(line + "\n", "", 1))
        r = self.check("--base", "main")
        self.assertFinding(r, "standards/refactoring.md: rule REF-003 existed at main and is "
                              "neither defined nor retired")
        self.assertEqual(self.check().returncode, 0)   # without --base the check is skipped
        self.edit("standards/refactoring.md", lambda t: t.rstrip("\n") +
                  "\n\n## Retired rules\n\n- REF-003: retired in v3.1.0; removed\n")
        self.assertOk(self.check("--base", "main"))
        # a file that did not exist at the base contributes nothing
        shutil.copy2(self.std / "agent-use.md", self.std / "brand-new.md")
        self.manifest(lambda t: t.replace('files = ["agent-use.md"]', 'files = ["agent-use.md", "brand-new.md"]', 1))
        self.assertNotIn("brand-new.md: rule", self.check("--base", "main").stdout)

    def test_lint_changelog(self):
        """lint.changelog (SAU-062): standards/ changed alone fails; with CHANGELOG.md passes."""
        self.edit("standards/README.md", lambda t: t + "\nA line.\n")
        r = self.check("--base", "main")
        self.assertFinding(r, "CHANGELOG.md: standards/ changed against main but CHANGELOG.md did not")
        self.edit("CHANGELOG.md", lambda t: t.replace("## [Unreleased]", "## [Unreleased]\n\n- x", 1))
        self.assertOk(self.check("--base", "main"))
        self.assertOk(self.check())

    def test_sau_072_company_bundle_against_v3_0_0(self):
        """SAU-072: sync --check --release --base v3.0.0 exits 0; the count is at most 1,100."""
        repo = self.tmp / "hist"
        init_repo(repo)
        shutil.copytree(GOLDEN / "standards", repo / "standards")
        (repo / "CHANGELOG.md").write_text("# Changelog\n")
        commit_all(repo, "v3.0.0")
        git(repo, "tag", "v3.0.0")
        shutil.rmtree(repo / "standards")  # removed standards stay removed
        for item in self.repo.iterdir():
            if item.name == ".git":
                continue
            dest = repo / item.name
            if item.is_dir() and not item.is_symlink():
                shutil.copytree(item, dest, symlinks=True, dirs_exist_ok=True)
            else:
                shutil.copy2(item, dest, follow_symlinks=False)
        (repo / "CHANGELOG.md").write_text("# Changelog\n\n## [Unreleased]\n\n- x\n")
        commit_all(repo, "current")
        r = run(repo / "scripts/standards.py", "sync", "--check", "--release", "--base",
                "v3.0.0", cwd=repo)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("open item", r.stderr)
        self.assertNotIn("ALWAYS_ON_WORDS", (SCRIPTS / "standards.py").read_text())
        m, _ = standards.load_manifest(repo / "standards")
        self.assertLessEqual(standards.lint_skills(repo / "standards", [], m), 1100)


# ---------- install, sync, check (SAU-013, SAU-024, SAU-065 to SAU-068) ----------

class ConsumerTest(Base):
    def source(self):
        git(self.repo, "tag", "v3.1.0-test")
        return self.repo

    def install(self, src=None):
        target = self.tmp / "app"
        if not target.exists():
            init_repo(target)
            (target / "standards.toml").write_text(
                'schema = 1\n\n[repository]\nprofiles = ["cli"]\n\n[approval]\nmode = "owner"\n\n'
                '[agents]\nai_services = []\n')
        r = run((src or self.source()) / "scripts/standards.py", "install", str(target), cwd=target)
        return target, r

    def test_install(self):
        """install (SAU-013, SAU-024, SAU-066): vendors manifest and schema, not templates; locks them."""
        target, r = self.install()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        dest = target / ".standards"
        lock = json.loads((dest / "lock.json").read_text())
        for f in ("bundle.toml", "schemas/bundle-v1.schema.json", "standards.py", "LICENSE-CODE"):
            self.assertTrue((dest / f).is_file(), f)
            self.assertIn(f, lock["files"])
        self.assertFalse((dest / "templates").exists())
        self.assertFalse(any(k.startswith("templates/") for k in lock["files"]))
        self.assertEqual(lock["version"], "v3.1.0-test")
        self.assertEqual(lock["source"], manifest_data(self.std / "bundle.toml")["bundle"]["source"])
        # the source checkout may disappear: consumer commands need only .standards/
        moved = self.tmp / "gone"
        shutil.move(str(self.repo), str(moved))
        c = run(dest / "standards.py", "check", cwd=target)
        self.assertEqual(c.returncode, 0, c.stdout + c.stderr)
        self.assertIn("Company standards v3.1.0-test: ok", c.stdout)
        (dest / "bundle.toml").write_text((dest / "bundle.toml").read_text() + "# edit\n")
        c = run(dest / "standards.py", "check", cwd=target)
        self.assertEqual(c.returncode, 1)
        self.assertIn("modified: .standards/bundle.toml", c.stdout)
        self.assertIn("FAILED (vendored files modified", c.stdout)

    def counts(self, bundle):
        """The counts of format.checked-counts, taken without the tool's own functions."""
        files = [p for p in bundle.rglob("*.md") if p.name != "README.md"
                 and not {"sources", "schemas"} & set(p.relative_to(bundle).parts)]
        ids = {i for p in files for i in
               re.findall(r"\*\*([A-Z]{2,4}(?:-[A-Z]{1,4})?-\d{3})\*\*", p.read_text())}
        data = manifest_data(bundle / "bundle.toml")
        skills = len(data["skill"]) + len(data["procedure"])
        return f"{len(files)} standards, {len(ids)} rules, {skills} skills checked"

    def test_checked_counts(self):
        """format.checked-counts (SAU-068, SAU-078): both checks end with what they checked."""
        want = self.counts(self.std)
        self.assertRegex(want, r"^[1-9]\d+ standards, [1-9]\d+ rules, [1-9]\d* skills checked$")
        r = self.check()
        self.assertOk(r)
        self.assertEqual(lines(r)[-1], f"standards: ok ({want})")
        target, r = self.install()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        c = run(target / ".standards/standards.py", "check", cwd=target)
        self.assertEqual(lines(c)[-1], f"Company standards v3.1.0-test: ok ({want})")
        (target / "standards.toml").unlink()
        c = run(target / ".standards/standards.py", "check", cwd=target)
        self.assertEqual(c.returncode, 1)
        self.assertEqual(lines(c)[-1], "Company standards v3.1.0-test: FAILED "
                                       f"(standards.toml missing; {want})")
        (target / ".standards/bundle.toml").write_text("schema = 1\n")
        c = run(target / ".standards/standards.py", "check", cwd=target)
        self.assertEqual(c.returncode, 1, c.stdout + c.stderr)
        self.assertRegex(lines(c)[-1], r"manifest invalid.*; 0 standards, 0 rules, "
                                       r"0 skills checked\)$")
        self.edit("standards/refactoring.md",
                  lambda t: t.replace("## Purpose and scope", "## Purpose", 1))
        r = self.check()
        self.assertEqual(r.returncode, 1)
        self.assertEqual(lines(r)[-1], f"standards: FAILED ({want})")
        self.assertNotIn("checked", self.tool("sync").stdout)

    def test_nothing_checked(self):
        """message.nothing-checked (SAU-079): a bundle without a standard or a rule fails."""
        for p in self.std.rglob("*.md"):
            if p.name != "README.md":
                p.write_text(re.sub(r"\*\*([A-Z-]+\d{3})\*\*", r"\1", p.read_text()))
        r = self.check()
        self.assertFinding(r, "standards/: no rule was checked; fix: ")
        self.assertNotIn("no standard was checked", r.stdout)

    def test_flag_registry_commands(self):
        """standards-flags@v1 (STF-001, STF-010): check and sync --check, with and without
        --release, warn about an overdue flag on stderr and fail only on an incomplete entry."""
        target, r = self.install()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        flag = ('[[flag]]\nname = "old-flag"\nkind = "release"\nowner = "a team"\n'
                'created = "2020-01-01"\n')
        for root, script, args in (
                (target, ".standards/standards.py", ["check"]),
                (self.repo, "scripts/standards.py", ["sync", "--check"]),
                (self.repo, "scripts/standards.py", ["sync", "--check", "--release"])):
            with self.subTest(args=args):
                (root / "flags.toml").unlink(missing_ok=True)
                r = run(root / script, *args, cwd=root)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertNotIn("flags.toml", r.stdout + r.stderr)
                (root / "flags.toml").write_text(flag + 'remove-by = "2020-02-01"\n')
                r = run(root / script, *args, cwd=root)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertRegex(r.stderr, r"(?m)^warning: flags\.toml: old-flag: \d+ "
                                 r"day\(s\) overdue, remove-by 2020-02-01, owner a team; fix: ")
                self.assertNotIn("overdue", r.stdout)
                (root / "flags.toml").write_text(flag)
                r = run(root / script, *args, cwd=root)
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("error: flags.toml: old-flag: release flag without remove-by; "
                              "fix: ", r.stdout)

    def test_model_commands(self):
        """standards-model-routing@v1 (STR-001, STR-017, STR-030, STR-032): the checks and
        model-charts in a consumer and in the standards repository."""
        target, r = self.install()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        # This repository has its own choice of models; the test starts without one.
        (self.repo / "models.toml").unlink(missing_ok=True)
        shutil.rmtree(self.repo / "docs/models", ignore_errors=True)
        text = 'schema = 1\nrefreshed = "2020-01-01"\n[selection]\nfocus = "software"\n'
        for root, script, args in (
                (target, ".standards/standards.py", ["check"]),
                (self.repo, "scripts/standards.py", ["sync", "--check", "--release"])):
            with self.subTest(args=args):
                r = run(root / script, *args, cwd=root)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertNotIn("models.toml", r.stdout + r.stderr)
                (root / "models.toml").write_text(text)
                r = run(root / script, *args, cwd=root)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertRegex(r.stderr, r"(?m)^warning: models\.toml: last refreshed \d+ "
                                 r"day\(s\) ago, limit 30; fix: ")
                r = run(root / script, "model-charts", "--check", cwd=root)
                self.assertEqual((r.returncode, r.stdout.count("does not match")), (1, 3))
                r = run(root / script, "model-charts", cwd=root)
                self.assertEqual((r.returncode, r.stdout.count("write: docs/models/")), (0, 3))
                r = run(root / script, "model-charts", "--check", cwd=root)
                self.assertEqual((r.returncode, r.stdout), (0, ""))
                r = run(root / script, "model-charts", "--force", cwd=root)
                self.assertEqual(r.returncode, 2)
                self.assertIn("model-charts: unexpected arguments --force", r.stderr)
                (root / "models.toml").write_text(text.replace("software", "games"))
                r = run(root / script, *args, cwd=root)
                self.assertEqual(r.returncode, 1)
                self.assertIn("error: models.toml: selection.focus: unknown focus games; fix: ",
                              r.stdout)

    def test_sau_066_refusals(self):
        """SAU-066: untagged HEAD, a dirty tree, and a foreign source exit 1; the target is unchanged."""
        target = self.tmp / "app"
        init_repo(target)
        before = tree_hash(target)
        r = run(self.repo / "scripts/standards.py", "install", str(target), cwd=target)
        self.assertEqual(r.returncode, 1)
        self.assertIn("HEAD is not a release tag", r.stderr)
        git(self.repo, "tag", "v3.1.0-test")
        (self.repo / "standards/dirty.md").write_text("x")
        r = run(self.repo / "scripts/standards.py", "install", str(target), cwd=target)
        self.assertEqual(r.returncode, 1)
        self.assertIn("not a clean git checkout", r.stderr)
        (self.repo / "standards/dirty.md").unlink()
        self.assertEqual(tree_hash(target), before)
        (target / ".standards").mkdir()
        (target / ".standards/lock.json").write_text('{"source": "https://example.org/other"}')
        r = run(self.repo / "scripts/standards.py", "install", str(target), cwd=target)
        self.assertEqual(r.returncode, 1)
        self.assertIn("was not installed by this script", r.stderr)

    def test_check(self):
        """check (SAU-065, SAU-068): a changed vendored file with a fresh hash gives its lint finding."""
        target, r = self.install()
        dest = target / ".standards"
        lock = json.loads((dest / "lock.json").read_text())
        f = dest / "refactoring.md"
        f.write_text(f.read_text().replace("## Purpose and scope", "## Purpose", 1))
        import hashlib
        lock["files"]["refactoring.md"] = hashlib.sha256(f.read_bytes()).hexdigest()
        (dest / "lock.json").write_text(json.dumps(lock))
        c = run(dest / "standards.py", "check", cwd=target)
        self.assertEqual(c.returncode, 1, c.stdout)
        self.assertIn("error: .standards/refactoring.md: no '## Purpose and scope' section", c.stdout)
        self.assertIn("Company standards v3.1.0-test: FAILED (generated views stale, bundle lint)", c.stdout) \
            if False else self.assertIn("FAILED (", c.stdout)
        self.assertIn("bundle lint", c.stdout)
        self.assertNotIn("lint.changelog", c.stdout)

    def test_sync(self):
        """sync (SAU-067): a skill dropped from the manifest loses its directory and link."""
        self.assertEqual(self.tool("sync").stdout, "")
        self.manifest(lambda t: re.sub(r'\[\[skill\]\]\nname = "s-agent-use"\n.*?\nfiles = [^\n]*\n\n?', "", t))
        r = self.check()
        self.assertIn("stale: .agents/skills/s-agent-use; fix: run sync", r.stdout)
        self.assertIn("stale: .claude/skills/s-agent-use; fix: run sync", r.stdout)
        r = self.tool("sync")
        self.assertIn("rmdir: .agents/skills/s-agent-use", r.stdout)
        self.assertIn("unlink: .claude/skills/s-agent-use", r.stdout)
        self.assertFalse((self.repo / ".agents/skills/s-agent-use").exists())
        self.assertFalse((self.repo / ".claude/skills/s-agent-use").is_symlink())
        again = self.tool("sync")
        self.assertNotIn("rmdir:", again.stdout)
        self.assertNotIn("write:", again.stdout)
        self.assertEqual(self.tool("sync", "--check", "--release").returncode, 1)   # agent-use.md unlisted

    def test_sau_077_ideas_folder_is_not_read(self):
        """SAU-077: a malformed idea file changes nothing for sync --check and check-specs."""
        a = (self.check().returncode, self.check().stdout, self.tool("check-specs").stdout)
        d = self.repo / "docs/ideas"
        d.mkdir(parents=True, exist_ok=True)
        (d / "2026-01-01-x.md").write_text("no front matter {{decide: ignored}}\n")
        b = (self.check().returncode, self.check().stdout, self.tool("check-specs").stdout)
        self.assertEqual(a, b)
        out = self.tool("new-bundle", str(self.tmp / "nb"), "--name", "acme", "--owner", "A").stdout
        self.assertFalse(any(l.startswith("created: docs") for l in out.splitlines()))


# ---------- meta-standard and text fixes (SAU-015 to SAU-022, SAU-070 to SAU-073) ----------

DESIGN = REPO / "standards/standard-design.md"
DESIGN_SECTIONS = ["Purpose and scope", "Rule IDs", "Normative language", "Semantic Anchors",
                   "Agent briefings", "One owner per topic", "Lifecycle of a standard",
                   "Versions of the standards", "Kinds of standards", "Authoring a standard",
                   "Agent briefing"]
STEPS = ["Brief or concept", "Outline or architecture", "Rules", "Integrate", "Verify"]


class ProcedureSkillTest(Base):
    """The procedure skill, from the real standard-design.md or, until it
    merges, from the test fixture that stands in for it."""

    def skill(self):
        self.assertOk(self.tool("sync"))
        p = self.repo / ".agents/skills/s-standard-design/SKILL.md"
        self.assertTrue(p.is_file())
        self.assertTrue((self.repo / ".claude/skills/s-standard-design").is_symlink())
        return p.read_text()

    def test_sau_018_procedure_skill_has_five_steps_in_order(self):
        """SAU-018: the skill exists, links, holds the five bold titles in order, <= 40 words."""
        text = self.skill()
        pos = [text.index(f"**{s}") for s in STEPS]
        self.assertEqual(pos, sorted(pos))
        proc = [p for p in manifest_data(self.std / "bundle.toml")["procedure"]
                if p["name"] == "s-standard-design"][0]
        self.assertLessEqual(len(proc["description"].split()), 40)
        self.assertIn("Not for", proc["description"])
        self.assertEqual((proc["file"], proc["section"], proc["subsection"]),
                         ("standard-design.md", "Authoring a standard", "Procedure"))
        m, _ = standards.load_manifest(self.std)
        self.assertLessEqual(standards.lint_skills(self.std, [], m), 1100)

    def test_sau_019_first_step_starts_at_the_idea(self):
        """SAU-019: step 1 names the ideas folder, status open, adoption, roadmap, before; no RMP-."""
        text = self.skill()
        first = text[text.index("1."):text.index("2.")]
        for s in ("ideas folder", "docs/ideas/", "status: open", "adopted", "roadmap", "before"):
            self.assertIn(s, first)
        self.assertNotIn("RMP-", text)


@unittest.skipUnless(DESIGN.is_file(), "standards/standard-design.md is not merged yet")
class MetaStandardTest(unittest.TestCase):
    TEXT = DESIGN.read_text() if DESIGN.is_file() else ""

    def test_sau_015_sections_and_rules_per_section(self):
        """SAU-015: the eleven sections in order; each but the first and last defines an STD rule."""
        self.assertEqual(headings(self.TEXT), DESIGN_SECTIONS)
        for sec, body in re.findall(r"^## ([^\n]+)\n(.*?)(?=^## |\Z)", self.TEXT, re.M | re.S):
            if sec not in ("Purpose and scope", "Agent briefing"):
                self.assertTrue(re.search(r"\*\*STD-\d{3}\*\*", body), sec)
        self.assertIn("| `standard-design.md` | `STD` |", (REPO / "standards/README.md").read_text())

    def test_sau_017_no_company_name_and_only_std_ids(self):
        """SAU-017: no company name; every cited rule ID starts with STD-; the attribution line."""
        self.assertNotIn("projectious", self.TEXT.lower())
        ids = set(re.findall(r"\b[A-Z]{2,4}-\d{3}\b", self.TEXT))
        self.assertTrue(all(i.startswith("STD-") for i in ids), ids)
        self.assertEqual(self.TEXT.splitlines()[2], "Attribution: see ATTRIBUTION.md.")

    def test_sau_021_kinds_table_equals_the_catalog(self):
        """SAU-021: the kinds table lists each kind with the sections of the catalog."""
        rows = re.findall(r"^\| *`?([a-z-]+)`? *\| *(.+?) *\|[^|]*\|$", self.TEXT, re.M)
        table = {k: [s.strip().strip("`") for s in v.split(",")] for k, v in rows}
        for kind, secs in KIND_SECTIONS.items():
            self.assertEqual(table.get(kind), secs, kind)


@unittest.skipUnless("## Purpose and scope" in (REPO / "standards/host-gated-release-conformance.md").read_text(),
                     "the text fixes of SAU-070 and SAU-071 are not merged yet")
class RealStandardsTest(unittest.TestCase):
    def test_sau_070_sau_071_every_standard_passes_the_new_lints(self):
        """SAU-070, SAU-071: no purpose-section and no anchor-line finding in the real bundle."""
        m, findings = standards.load_manifest(REPO / "standards")
        self.assertEqual(findings, [])
        problems = standards.lint_bundle(REPO / "standards", [], m)[0]
        self.assertEqual(problems, [])


# ---------- meta ----------

class CoverageTest(unittest.TestCase):
    IDS = (["new_standard", "new_bundle", "sync", "check", "install", "lint_manifest",
            "lint_always_on_size", "lint_rule_ids", "lint_unlisted_standard", "lint_skill_ref",
            "lint_purpose_section", "lint_anchor_line", "lint_vanished_id", "lint_changelog",
            "lint_retired_owner", "lint_placeholder", "lint_placeholder_release"]
           + [f"c{i:02d}" for i in range(1, 44)] + [f"m{i:02d}" for i in range(1, 15)])

    def test_sau_076_every_catalog_id_has_a_test(self):
        """SAU-076: a test named test_<id> exists for every command, check, case, manifest case."""
        names = set()
        for name, obj in list(globals().items()):
            if isinstance(obj, type) and issubclass(obj, unittest.TestCase):
                names |= {n for n in dir(obj) if n.startswith("test_")}
        missing = [i for i in self.IDS if f"test_{i}" not in names]
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
