# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Tests for scripts/standards.py (stdlib unittest, temporary directories).

Run: python3 -m unittest discover -s scripts/tests -p 'test_standards.py' -v
"""
import contextlib, datetime, importlib.util, io, json, os, shutil, subprocess
import sys, tempfile, unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
REPO = SCRIPTS.parent
SPEC = importlib.util.spec_from_file_location("standards", SCRIPTS / "standards.py")
standards = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(standards)

GIT_ENV = {
    "GIT_AUTHOR_NAME": "test", "GIT_AUTHOR_EMAIL": "test@example.invalid",
    "GIT_COMMITTER_NAME": "test", "GIT_COMMITTER_EMAIL": "test@example.invalid",
    "GIT_AUTHOR_DATE": "2026-01-01T00:00:00Z",
    "GIT_COMMITTER_DATE": "2026-01-01T00:00:00Z",
    "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
}


def setUpModule():
    os.environ.update(GIT_ENV)


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), "-c", "commit.gpgsign=false",
                    "-c", "tag.gpgsign=false", *args],
                   check=True, capture_output=True, text=True)


def init_repo(path):
    path.mkdir(parents=True, exist_ok=True)
    git(path, "init", "-q", "-b", "main")


def commit_all(repo, message="change"):
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "--allow-empty", "-m", message)


def put(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class TempDir(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)


# ---------- bundle lint ----------

README = """# Bundle

## Rule IDs

| File | Prefix |
|---|---|
| `a.md` | `AAA` |
| `b.md` | `BBB` |
| `languages/<language>.md` | `LNG-<LANG>` (see `language-guides.md`) |

## Other
"""

BRIEFING = "\n## Agent briefing\n\n> Short.\n"


class LintTest(TempDir):
    def bundle(self, a, b="# B\n\n- **BBB-001** Rule.\n" + BRIEFING):
        put(self.tmp / "README.md", README)
        put(self.tmp / "a.md", a)
        put(self.tmp / "b.md", b)
        return self.tmp

    def problems(self, a, **kw):
        return standards.lint_bundle(self.bundle(a, **kw))[0]

    def assertProblem(self, problems, text):
        self.assertTrue(any(text in p for p in problems),
                        f"{text!r} not in {problems}")

    def test_clean_bundle(self):
        self.assertEqual(self.problems(
            "# A\n\n- **AAA-001** Rule; see `BBB-001`.\n" + BRIEFING), [])

    def test_duplicate_id(self):
        p = self.problems("# A\n\n- **AAA-001** One.\n- **AAA-001** Two.\n" + BRIEFING)
        self.assertProblem(p, "a.md:4: rule ID AAA-001 is already defined at a.md:3")

    def test_wrong_prefix(self):
        p = self.problems("# A\n\n- **AAA-001** One.\n- **BBB-002** Two.\n" + BRIEFING)
        self.assertProblem(p, "a.md:4: rule ID BBB-002 has the wrong prefix")

    def test_code_span_and_fence_are_not_definitions(self):
        text = ("# A\n\n- **AAA-001** One. Example: `- **AAA-001** x`.\n\n"
                "```text\n- **AAA-001** fenced\n```\n" + BRIEFING)
        self.assertEqual(self.problems(text), [])

    def test_unresolved_reference(self):
        p = self.problems("# A\n\n- **AAA-001** See `BBB-009`.\n" + BRIEFING)
        self.assertProblem(p, "a.md:3: reference `BBB-009` is not a defined")

    def test_unknown_prefix_reference_is_an_example(self):
        self.assertEqual(self.problems(
            "# A\n\n- **AAA-001** Requirement IDs such as `PAY-012`.\n" + BRIEFING), [])

    def test_retired_reference_resolves_and_redefinition_fails(self):
        ok = ("# A\n\n- **AAA-001** One; replaces `AAA-002`.\n" + BRIEFING +
              "\n## Retired rules\n\n- AAA-002: retired in v3.0.0; see AAA-001\n")
        self.assertEqual(self.problems(ok), [])
        bad = ("# A\n\n- **AAA-001** One.\n- **AAA-002** Again.\n" + BRIEFING +
               "\n## Retired rules\n\n- AAA-002: retired in v3.0.0; see AAA-001\n")
        self.assertProblem(self.problems(bad), "rule ID AAA-002 was retired")

    def test_former_id_reference_resolves(self):
        text = ("# A\n\n- **AAA-001** One.\n" + BRIEFING +
                "\n## Former rule IDs\n\n| Former ID | ID |\n|---|---|\n"
                "| `PW-AG-030` | `AAA-001` |\n")
        b = "# B\n\n- **BBB-001** Was `PW-AG-030`.\n" + BRIEFING
        self.assertEqual(self.problems(text, b=b), [])

    def test_unnumbered_file_and_missing_prefix(self):
        put(self.tmp / "c.md", "# C\n\n- **CCC-001** Rule.\n" + BRIEFING)
        p = self.problems("# A\n\nNo rules.\n" + BRIEFING)
        self.assertProblem(p, "a.md: defines no rule IDs")
        self.assertProblem(p, "c.md:3: c.md has no rule-ID prefix")

    def test_language_prefix_from_language_guides(self):
        put(self.tmp / "language-guides.md", "# L\n\n| Key | Guide | Prefix |\n"
            "|---|---|---|\n| `python` | [Python](languages/python.md) | `LNG-PY` |\n"
            + BRIEFING)
        put(self.tmp / "languages/python.md",
            "# P\n\n- **LNG-PY-001** Rule.\n- **LNG-GO-002** Bad.\n" + BRIEFING)
        p = self.problems("# A\n\n- **AAA-001** One.\n" + BRIEFING)
        self.assertProblem(p, "languages/python.md:4: rule ID LNG-GO-002 has the "
                              "wrong prefix for languages/python.md; fix: use LNG-PY")
        self.assertFalse(any("LNG-PY-001" in x for x in p), p)

    def test_briefing_length(self):
        long = "\n## Agent briefing\n\n" + "> line\n>\n" * 7
        p = self.problems("# A\n\n- **AAA-001** One.\n" + long)
        self.assertProblem(p, "a.md: agent briefing has 7 lines")
        p = self.problems("# A\n\n- **AAA-001** One.\n")
        self.assertProblem(p, "a.md: no '## Agent briefing' section")

    def test_broken_link_and_anchor(self):
        text = ("# A\n\n## Some `code` heading\n\n- **AAA-001** See "
                "[b](b.md#nope), [gone](gone.md), [ok](#some-code-heading), "
                "[ext](https://example.com) and `[x](not-a-link.md)`.\n" + BRIEFING)
        p = self.problems(text)
        self.assertProblem(p, "a.md:5: link b.md#nope points to a missing heading")
        self.assertProblem(p, "a.md:5: link gone.md points to a missing file")
        self.assertEqual(len([x for x in p if "link" in x]), 2, p)

    def test_duplicate_reported_at_stray_occurrence(self):
        # a.md sorts first and mentions BBB-001 in bold; b.md owns it.
        p = self.problems("# A\n\n- **AAA-001** One; see **BBB-001**.\n" + BRIEFING)
        self.assertProblem(p, "a.md:3: rule ID BBB-001 is already defined at b.md:3")
        self.assertFalse(any(x.startswith("b.md:3: rule ID BBB-001 is already")
                             for x in p), p)

    def test_unclosed_fence_warns(self):
        warnings = []
        text = "# A\n\n- **AAA-001** One.\n" + BRIEFING + "\n```text\nnever closed\n"
        problems = standards.lint_bundle(self.bundle(text), warnings)[0]
        self.assertEqual(problems, [])
        self.assertTrue(any(w.startswith("a.md:9: code fence is never closed")
                            for w in warnings), warnings)

    def test_github_slug(self):
        self.assertEqual(standards.github_slug("B. Verb–resource style (kubectl)"),
                         "b-verbresource-style-kubectl")
        self.assertEqual(standards.github_slug("Migration from `spec/` to `docs/specs/`"),
                         "migration-from-spec-to-docsspecs")


class SkillLintTest(TempDir):
    def patch(self, name, value):
        old = getattr(standards, name)
        setattr(standards, name, value)
        self.addCleanup(setattr, standards, name, old)

    def lint(self, text="# A\n\n- **AAA-001** One.\n" + BRIEFING):
        put(self.tmp / "README.md", README)
        put(self.tmp / "a.md", text)
        put(self.tmp / "b.md", "# B\n\n- **BBB-001** Rule.\n" + BRIEFING)
        problems = []
        total = standards.lint_skills(self.tmp, problems)
        return problems, total

    def test_shipped_descriptions_pass(self):
        for skill, desc in ([(s, d) for s, d, _ in standards.SKILLS]
                            + [(p[0], p[1]) for p in standards.PROCEDURES]):
            self.assertLessEqual(len(desc.split()), standards.DESCRIPTION_WORDS, skill)
            self.assertIn("Not for", desc, skill)
        problems = []
        standards.lint_skills(REPO / "standards", problems)
        self.assertEqual(problems, [])

    def test_long_description_and_missing_not_for(self):
        self.patch("SKILLS", [("s-x", "word " * 41, ["a.md"])])
        self.patch("PROCEDURES", [("s-y", "Use it. Not for z (s-z).", "a.md", "S", "T")])
        problems, total = self.lint()
        self.assertTrue(any("skill s-x description has 41 words" in p
                            for p in problems), problems)
        self.assertTrue(any("skill s-x description has no 'Not for" in p
                            for p in problems), problems)
        self.assertFalse(any("s-y" in p for p in problems), problems)

    def test_briefing_words_and_always_on_total(self):
        self.patch("SKILLS", [("s-x", "Use it. Not for z (s-z).", ["a.md"])])
        self.patch("PROCEDURES", [])
        self.patch("ALWAYS_ON", [("a", "a.md")])
        self.patch("ALWAYS_ON_WORDS", 50)
        long = "\n## Agent briefing\n\n> " + "word " * 81 + "\n"
        problems, total = self.lint("# A\n\n- **AAA-001** One.\n" + long)
        self.assertTrue(any("a.md: agent briefing has 81 words" in p
                            for p in problems), problems)
        self.assertEqual(total, 81 + 6)
        self.assertTrue(any("always-on context has 87 words" in p
                            for p in problems), problems)

    def test_on_demand_must_match(self):
        self.patch("SKILLS", [("s-x", "Use it. Not for z (s-z).", ["a.md"])])
        self.patch("PROCEDURES", [])
        self.patch("ON_DEMAND", {"s-x": ["missing/*.md"]})
        problems, _ = self.lint()
        self.assertTrue(any("ON_DEMAND s-x lists missing/*.md" in p
                            for p in problems), problems)

    def test_on_demand_file_is_listed_not_inlined(self):
        put(self.tmp / "a.md", "# A\n\n## Purpose and scope\n\n## Rules\n\n"
            "- **AAA-001** One.\n\n## Retired rules\n" + BRIEFING)
        put(self.tmp / "map.md", "# The map\n\nBODY-TEXT\n" + BRIEFING)
        self.patch("ON_DEMAND", {"s-x": ["map.md"]})
        text = standards.skill_text(self.tmp, "p/", "s-x", "d", ["a.md"])
        self.assertIn("- The map: `p/map.md`", text)
        self.assertNotIn("BODY-TEXT", text)
        self.assertIn("- Rules\n", text)
        for boiler in ("Purpose and scope", "Retired rules", "Agent briefing"):
            self.assertNotIn(f"- {boiler}", text)


# ---------- repository settings ----------

VALID_SETTINGS = """schema = 1

[repository]
profiles = ["cli", "library"]
languages = ["python"]

[[repository.exceptions]]
rule = "SEC-004"
reason = "test"
approved_by = "owner"
expires = "2027-01-01"

[approval]
mode = "owner"
"""


class SettingsTest(TempDir):
    TODAY = datetime.date(2026, 6, 1)

    def check(self, text):
        if text is not None:
            put(self.tmp / "standards.toml", text)
        return standards.check_settings(self.tmp, REPO / "standards",
                                        {"SEC-004"}, {"SEC-099"}, self.TODAY)

    def assertProblem(self, problems, text):
        self.assertTrue(any(text in p for p in problems),
                        f"{text!r} not in {problems}")

    def test_valid(self):
        self.assertEqual(self.check(VALID_SETTINGS), [])

    def test_missing_file(self):
        p = self.check(None)
        self.assertEqual(len(p), 1)
        self.assertIn("standards.toml: missing", p[0])
        self.assertIn('mode = "owner"', p[0])

    def test_bad_enum(self):
        p = self.check(VALID_SETTINGS.replace('"library"', '"desktop"'))
        self.assertProblem(p, "repository.profiles[1]: 'desktop' is not allowed")

    def test_unknown_key(self):
        self.assertProblem(self.check(VALID_SETTINGS + "colour = 1\n"),
                           "approval.colour: unknown key")

    def test_pre_approved_without_classes(self):
        p = self.check(VALID_SETTINGS.replace('mode = "owner"',
                                              'mode = "pre-approved"'))
        self.assertProblem(p, "approval: missing required key 'pre_approved' "
                              "(because mode is 'pre-approved')")
        p = self.check(VALID_SETTINGS + 'pre_approved = ["docs-only"]\n')
        self.assertProblem(p, "approval: must not set pre_approved")

    def test_unknown_rule_exception(self):
        p = self.check(VALID_SETTINGS.replace("SEC-004", "SEC-777"))
        self.assertProblem(p, "repository.exceptions[0].rule: 'SEC-777' is not "
                              "a defined rule ID")
        p = self.check(VALID_SETTINGS.replace("SEC-004", "SEC-099"))
        self.assertProblem(p, "'SEC-099' is retired")

    def test_expired_exception(self):
        p = self.check(VALID_SETTINGS.replace("2027-01-01", "2026-05-31"))
        self.assertProblem(p, "repository.exceptions[0].expires: exception "
                              "expired on 2026-05-31")

    def test_scalar_repository_does_not_crash(self):
        p = self.check('schema = 1\nrepository = 1\n[approval]\nmode = "owner"\n')
        self.assertProblem(p, "repository: 1 is not an object")

    def test_boolean_is_not_a_number(self):
        p = self.check(VALID_SETTINGS.replace("schema = 1", "schema = true"))
        self.assertProblem(p, "schema: True is not 1")
        self.assertTrue(standards.json_eq(1, 1.0))
        self.assertFalse(standards.json_eq(True, 1))
        self.assertFalse(standards.json_eq([1], [True]))

    def test_pattern_dollar_rejects_trailing_newline(self):
        p = self.check(VALID_SETTINGS + '\n[writing]\nlanguage = "en\\n"\n')
        self.assertProblem(p, "writing.language: 'en\\n' does not match")
        self.assertEqual(self.check(VALID_SETTINGS + '\n[writing]\nlanguage = "en"\n'), [])

    def test_unsupported_schema_keyword_fails_loudly(self):
        schema = {"type": "object", "patternProperties": {}}
        with self.assertRaises(SystemExit) as cm:
            standards.validate({}, schema, schema, [], [])
        self.assertIn("unsupported keyword(s) patternProperties", str(cm.exception.code))

    def test_else_branch_message(self):
        schema = {"type": "object", "if": {"properties": {"mode": {"const": "x"}}},
                  "else": {"not": {"required": ["extra"]}}}
        errors = []
        standards.validate({"mode": "y", "extra": 1}, schema, schema, [], errors)
        self.assertEqual(errors, [("(top level)", "must not set extra (because "
                                   "mode is not 'x')", "remove it")])

    def test_unquoted_date(self):
        p = self.check(VALID_SETTINGS.replace('"2027-01-01"', "2027-01-01"))
        self.assertProblem(p, 'is not a string; fix: quote it: "2027-01-01"')


# ---------- check-specs ----------

class SpecsTest(TempDir):
    def setUp(self):
        super().setUp()
        self.repo = self.tmp / "repo"
        init_repo(self.repo)

    def version(self, slug, n, kind="feature", basis=(), status="draft",
                root="docs/specs", security=True, extra=""):
        vdir = self.repo / root / slug / f"v{n}"
        lines = [f'slug = "{slug}"']
        if kind:
            lines.append(f'kind = "{kind}"')
        lines += [f"version = {n}", f'status = "{status}"']
        if n > 1:
            lines.append(f'supersedes = "{slug}@v{n - 1}"')
        if basis is not None:
            lines.append("basis = [" + ", ".join(f'"{b}"' for b in basis) + "]")
        put(vdir / "SPEC.toml", "\n".join(lines) + "\n" + extra)
        req = "# Requirements\n\n- R-001 The system shall work.\n"
        if security:
            req += "\n## Security and data\n\nHandles no secrets or data.\n"
        put(vdir / "requirements.md", req)
        put(vdir / "interfaces.toml", "[operations]\n")
        put(vdir / "journeys.md", "# Journeys\n")
        put(vdir / "overview.md", f"# {slug} v{n}\n")
        if status == "frozen":
            put(vdir / "FREEZE.sha256", standards.freeze_lines(vdir))
        return vdir

    def run_check(self, base=None):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as cm:
            standards.cmd_check_specs(self.repo, base)
        return cm.exception.code, out.getvalue()

    def assertFails(self, text, base=None):
        code, out = self.run_check(base)
        self.assertEqual(code, 1, out)
        self.assertIn(text, out)

    def assertPasses(self, base=None):
        code, out = self.run_check(base)
        self.assertEqual(code, 0, out)

    def tag(self, slug, n):
        git(self.repo, "tag", f"spec/{slug}/v{n}")

    def test_valid_chain(self):
        self.version("shop-concept", 1, "concept", status="frozen")
        self.version("shop-architecture", 1, "architecture",
                     ["shop-concept@v1"], status="frozen")
        self.version("payments", 1, "feature", ["shop-architecture@v1"])
        commit_all(self.repo)
        self.tag("shop-concept", 1)
        self.tag("shop-architecture", 1)
        self.assertPasses()

    def test_feature_on_concept_without_architecture(self):
        self.version("shop-concept", 1, "concept")
        self.version("payments", 1, "feature", ["shop-concept@v1"])
        self.assertPasses()

    def test_wrong_basis_kind(self):
        self.version("shop-concept", 1, "concept")
        self.version("shop-architecture", 1, "architecture", ["shop-concept@v1"])
        self.version("payments", 1, "feature", ["shop-concept@v1"])
        self.assertFails("docs/specs/payments/v1/SPEC.toml: a feature names one "
                         "or more architecture versions in basis "
                         "(shop-concept@v1 is a concept)")

    def test_basis_must_resolve_and_be_frozen_when_frozen(self):
        self.version("shop-concept", 1, "concept")
        self.version("shop-architecture", 1, "architecture",
                     ["shop-concept@v1"], status="frozen")
        self.version("payments", 1, "feature", ["missing@v1"])
        code, out = self.run_check()
        self.assertIn("basis entry 'shop-concept@v1' is not frozen", out)
        self.assertIn("basis entry 'missing@v1' does not resolve", out)

    def test_missing_security_section(self):
        self.version("shop-concept", 1, "concept", security=False)
        self.assertFails("docs/specs/shop-concept/v1/requirements.md: no "
                         "non-empty '## Security and data' section")

    def test_empty_security_section(self):
        vdir = self.version("shop-concept", 1, "concept", security=False)
        put(vdir / "requirements.md", "# R\n\n## Security and data\n\n## Next\n\nx\n")
        self.assertFails("no non-empty '## Security and data' section")

    def test_kind_required_and_consistent(self):
        self.version("payments", 1, kind=None, basis=None)
        self.assertFails("docs/specs/payments/v1/SPEC.toml: kind None must be one of")

    def test_legacy_frozen_version_without_kind(self):
        self.version("payments", 1, kind=None, basis=None, status="frozen",
                     security=False)
        commit_all(self.repo)
        self.tag("payments", 1)
        self.assertPasses()
        self.assertPasses(base="main")

    def test_newly_frozen_version_without_kind_fails_with_base(self):
        commit_all(self.repo, "empty")
        self.version("payments", 1, kind=None, basis=None, status="frozen")
        commit_all(self.repo)
        self.assertFails("kind None must be one of", base="main~1")

    def test_legacy_spec_root(self):
        self.version("payments", 1, "concept", root="spec")
        self.assertFails("spec/: specifications ['payments'] live outside "
                         "docs/specs/; fix: on a chore/ branch run "
                         "`mkdir -p docs && git mv spec docs/specs`")

    def test_unmigrated_legacy_root_is_not_reported_deleted(self):
        self.version("payments", 1, kind=None, basis=None, status="frozen",
                     root="spec", security=False)
        commit_all(self.repo)
        code, out = self.run_check(base="main")
        self.assertEqual(code, 1, out)
        self.assertIn("spec/: specifications ['payments'] live outside", out)
        self.assertNotIn("was deleted", out)

    def test_migration_moved_identical_passes_with_base(self):
        self.version("shop-concept", 1, "concept", status="frozen", root="spec")
        commit_all(self.repo, "old layout")
        self.tag("shop-concept", 1)
        git(self.repo, "branch", "before")
        (self.repo / "docs").mkdir()
        git(self.repo, "mv", "spec", "docs/specs")
        commit_all(self.repo, "chore: move specifications to docs/specs")
        self.assertPasses(base="before")
        self.assertPasses()

    def test_moved_and_changed_fails_with_base(self):
        self.version("shop-concept", 1, "concept", status="frozen", root="spec")
        commit_all(self.repo, "old layout")
        git(self.repo, "branch", "before")
        (self.repo / "docs").mkdir()
        git(self.repo, "mv", "spec", "docs/specs")
        new = self.repo / "docs/specs/shop-concept/v1"
        put(new / "overview.md", "# changed\n")
        put(new / "FREEZE.sha256", standards.freeze_lines(new))
        self.assertFails("docs/specs/shop-concept/v1: frozen at before but "
                         "changed", base="before")

    def test_deleted_version_fails_with_base(self):
        self.version("shop-concept", 1, "concept")
        commit_all(self.repo)
        git(self.repo, "branch", "before")
        shutil.rmtree(self.repo / "docs/specs/shop-concept")
        self.assertFails("docs/specs/shop-concept/v1: exists at before "
                         "(docs/specs/shop-concept/v1) but was deleted",
                         base="before")

    def test_frozen_content_changed_vs_tag_fails(self):
        vdir = self.version("shop-concept", 1, "concept", status="frozen")
        commit_all(self.repo)
        self.tag("shop-concept", 1)
        put(vdir / "overview.md", "# changed\n")
        put(vdir / "FREEZE.sha256", standards.freeze_lines(vdir))
        self.assertFails("docs/specs/shop-concept/v1: content differs from tag "
                         "spec/shop-concept/v1")

    def test_missing_tag_and_freeze_mismatch(self):
        vdir = self.version("shop-concept", 1, "concept", status="frozen")
        put(vdir / "overview.md", "# edited after freeze\n")
        code, out = self.run_check()
        self.assertIn("files do not match FREEZE.sha256", out)
        self.assertIn("tag spec/shop-concept/v1 is missing", out)

    def concept_and_feature_frozen(self):
        self.version("shop-concept", 1, "concept", status="frozen")
        self.version("payments", 1, "feature", ["shop-concept@v1"], status="frozen")
        commit_all(self.repo)
        self.tag("shop-concept", 1)
        self.tag("payments", 1)

    def test_frozen_feature_on_concept_survives_new_architecture(self):
        self.concept_and_feature_frozen()
        git(self.repo, "branch", "before")
        self.version("shop-architecture", 1, "architecture", ["shop-concept@v1"])
        self.assertPasses()
        self.assertPasses(base="before")
        # A new feature version must name the architecture.
        self.version("payments", 2, "feature", ["shop-concept@v1"],
                     extra="")
        put(self.repo / "docs/specs/payments/v2/CHANGES.md", "Nothing.\n")
        self.assertFails("docs/specs/payments/v2/SPEC.toml: a feature names one "
                         "or more architecture versions", base="before")

    def test_feature_frozen_on_branch_must_name_architecture_with_base(self):
        self.version("shop-concept", 1, "concept", status="frozen")
        self.version("shop-architecture", 1, "architecture", ["shop-concept@v1"])
        commit_all(self.repo)
        self.tag("shop-concept", 1)
        git(self.repo, "branch", "before")
        self.version("payments", 1, "feature", ["shop-concept@v1"], status="frozen")
        self.assertFails("a feature names one or more architecture versions",
                         base="before")

    def test_feature_frozen_after_architecture_fails_without_base(self):
        # Round 2: without --base, only a version whose freeze tag predates
        # the architecture keeps a concept-only basis.
        self.version("shop-concept", 1, "concept", status="frozen")
        commit_all(self.repo)
        self.tag("shop-concept", 1)
        self.version("shop-architecture", 1, "architecture", ["shop-concept@v1"])
        commit_all(self.repo)
        self.version("cart", 1, "feature", ["shop-concept@v1"], status="frozen")
        commit_all(self.repo)
        self.tag("cart", 1)
        self.assertFails("docs/specs/cart/v1/SPEC.toml: a feature names one or "
                         "more architecture versions")

    def test_basis_and_slug_reject_trailing_newline(self):
        self.version("shop-concept", 1, "concept")
        self.version("payments", 1, "feature", ["shop-concept@v1\\n"])
        self.assertFails("basis entry 'shop-concept@v1\\n' is not '<slug>@v<N>'")
        (self.repo / "docs/specs/gg\n").mkdir()
        self.assertFails("docs/specs/gg\n: invalid slug")

    def test_symlinked_docs_directory_is_rejected(self):
        outside = self.tmp / "outside"
        self.version("shop-concept", 1, "concept")
        shutil.move(str(self.repo / "docs"), str(outside))
        os.symlink(outside, self.repo / "docs")
        code, out = self.run_check()
        self.assertEqual(code, 1, out)
        self.assertIn("error: docs: is a symlink", out)
        self.assertNotIn("cannot hash", out)

    def test_control_character_in_file_name_is_rejected(self):
        vdir = self.version("shop-concept", 1, "concept", status="frozen")
        commit_all(self.repo)
        self.tag("shop-concept", 1)
        put(vdir / "we\nird.md", "x\n")
        for base in (None, "main"):
            code, out = self.run_check(base)
            self.assertEqual(code, 1, out)
            self.assertIn("file name contains a control character", out)
            self.assertNotIn("cannot hash", out)

    def test_non_ascii_file_name_in_frozen_version(self):
        vdir = self.version("shop-concept", 1, "concept")
        put(vdir / "diagrams/übersicht.md", "x\n")
        put(vdir / "SPEC.toml", (vdir / "SPEC.toml").read_text().replace("draft", "frozen"))
        put(vdir / "FREEZE.sha256", standards.freeze_lines(vdir))
        commit_all(self.repo)
        self.tag("shop-concept", 1)
        self.assertPasses()
        self.assertPasses(base="main")
        put(vdir / "diagrams/übersicht.md", "changed\n")
        self.assertFails("frozen at main but changed", base="main")

    def test_ignored_files_do_not_count_untracked_files_do(self):
        vdir = self.version("shop-concept", 1, "concept", status="frozen")
        commit_all(self.repo)
        self.tag("shop-concept", 1)
        put(self.repo / ".git/info/exclude", ".DS_Store\n")
        put(vdir / ".DS_Store", "junk")
        self.assertPasses()
        self.assertPasses(base="main")
        put(vdir / "extra.md", "new\n")
        code, out = self.run_check(base="main")
        self.assertIn("files do not match FREEZE.sha256", out)
        self.assertIn("content differs from tag", out)
        self.assertIn("frozen at main but changed", out)

    def test_symlinks_are_rejected(self):
        vdir = self.version("shop-concept", 1, "concept")
        os.symlink("overview.md", vdir / "link.md")
        os.symlink(vdir, self.repo / "docs/specs/shop-concept/v2")
        os.symlink(self.repo / "docs/specs/shop-concept",
                   self.repo / "docs/specs/other")
        code, out = self.run_check()
        self.assertEqual(code, 1, out)
        for where in ("docs/specs/shop-concept/v1/link.md",
                      "docs/specs/shop-concept/v2", "docs/specs/other"):
            self.assertIn(f"error: {where}: is a symlink", out)
        self.assertNotIn("docs/specs/shop-concept/v2: missing", out)

    def test_crlf_freeze_manifest(self):
        vdir = self.version("shop-concept", 1, "concept", status="frozen")
        crlf = standards.freeze_lines(vdir).replace("\n", "\r\n")
        (vdir / "FREEZE.sha256").write_bytes(crlf.encode())
        code, out = self.run_check()
        self.assertNotIn("files do not match FREEZE.sha256", out)

    def test_bad_spec_field_types(self):
        vdir = self.version("shop-concept", 1, "concept", extra="")
        text = (vdir / "SPEC.toml").read_text()
        put(vdir / "SPEC.toml", text.replace('kind = "concept"', 'kind = ["concept"]'))
        self.assertFails("kind ['concept'] must be one of")
        put(vdir / "SPEC.toml", text.replace("version = 1", "version = true"))
        self.assertFails("slug/version must be 'shop-concept'/1")

    def test_changes_md_lists_exactly_the_changed_files(self):
        self.version("shop-concept", 1, "concept")
        v2 = self.version("shop-concept", 2, "concept")
        put(v2 / "CHANGES.md", "Changed `overview.md` and `journeys.md`.\n")
        put(v2 / "requirements.md", (v2 / "requirements.md").read_text() + "- R-002 x\n")
        code, out = self.run_check()
        self.assertIn("v2/CHANGES.md: does not list changed file requirements.md", out)
        self.assertNotIn("SPEC.toml", out)
        self.assertIn("v2/CHANGES.md: lists unchanged file journeys.md", out)
        self.assertNotIn("does not list changed file overview.md", out)

    def test_draft_with_freeze_manifest(self):
        vdir = self.version("shop-concept", 1, "concept")
        put(vdir / "FREEZE.sha256", standards.freeze_lines(vdir))
        self.assertFails("draft must not contain FREEZE.sha256")

    def test_layout_rules(self):
        self.version("shop-concept", 1, "concept")
        self.version("shop-concept", 3, "concept")
        put(self.repo / "docs/specs/shop-concept/notes.md", "x\n")
        self.version("bad-v2", 1, "concept")
        put(self.repo / "docs/specs/README.md", "x\n")
        code, out = self.run_check()
        self.assertIn("docs/specs/shop-concept: versions ['v1', 'v3'] must be "
                      "v1..vN without gaps", out)
        self.assertIn("docs/specs/shop-concept: unexpected entries ['notes.md']", out)
        self.assertIn("docs/specs/bad-v2: invalid slug", out)
        self.assertIn("docs/specs/README.md: unexpected file", out)
        self.assertIn("docs/specs/shop-concept/v3: missing CHANGES.md", out)


# ---------- install ----------

class InstallTest(TempDir):
    def make_source(self, with_graph):
        src = self.tmp / "src"
        shutil.copytree(REPO / "standards", src / "standards")
        (src / "scripts").mkdir()
        shutil.copy2(SCRIPTS / "standards.py", src / "scripts/standards.py")
        shutil.copy2(REPO / "LICENSE-CODE", src / "LICENSE-CODE")
        if with_graph:
            put(src / "scripts/git-graph.py", "print('graph')\n")
        init_repo(src)
        commit_all(src, "release")
        git(src, "tag", "v9.9.9")
        return src

    def install(self, src):
        target = self.tmp / "target"
        init_repo(target)
        r = subprocess.run([sys.executable, str(src / "scripts/standards.py"),
                            "install", str(target)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        return target / ".standards"

    def test_install_copies_git_graph(self):
        dest = self.install(self.make_source(with_graph=True))
        self.assertEqual((dest / "git-graph.py").read_text(), "print('graph')\n")
        lock = json.loads((dest / "lock.json").read_text())
        self.assertIn("git-graph.py", lock["files"])
        self.assertEqual(lock["version"], "v9.9.9")
        r = subprocess.run([sys.executable, str(dest / "standards.py"), "check"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("error: standards.toml: missing", r.stdout)
        self.assertNotIn("modified:", r.stdout)

    def test_skills_use_prefix_and_legacy_skills_are_removed(self):
        src = self.make_source(with_graph=False)
        target = self.tmp / "target"
        init_repo(target)
        legacy = target / ".agents/skills/standard-security"
        put(legacy / "SKILL.md", standards.GENERATED + "\nold\n")
        (target / ".claude/skills").mkdir(parents=True)
        (target / ".claude/skills/standard-security").symlink_to(
            "../../.agents/skills/standard-security")
        own = target / ".agents/skills/standard-own"
        put(own / "SKILL.md", "not generated\n")
        r = subprocess.run([sys.executable, str(src / "scripts/standards.py"),
                            "install", str(target)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertFalse(legacy.exists())
        self.assertFalse((target / ".claude/skills/standard-security").is_symlink())
        self.assertTrue(own.exists(), "a repository's own skill is kept")
        names = sorted(d.name for d in (target / ".agents/skills").iterdir())
        for name in names:
            if name != "standard-own":
                self.assertTrue(name.startswith(standards.SKILL_PREFIX), name)
        self.assertIn("s-pause", names)
        self.assertIn("s-resume", names)
        pause = (target / ".agents/skills/s-pause/SKILL.md").read_text()
        self.assertIn("name: s-pause", pause)
        self.assertIn("**AUS-023**", pause)
        self.assertNotIn("**AUS-025**", pause)
        resume = (target / ".agents/skills/s-resume/SKILL.md").read_text()
        self.assertIn("**AUS-025**", resume)
        self.assertNotIn("**AUS-023**", resume)

    def test_procedure_without_section_fails(self):
        bundle = self.tmp / "b"
        put(bundle / "agent-use.md", "# Agent use\n\n## Other\n\ntext\n")
        with self.assertRaises(SystemExit):
            standards.procedure_text(bundle, "", "s-pause", "d", "agent-use.md",
                                     "Session pause and resume", "Pause")

    def test_non_release_tag_is_not_a_version(self):
        src = self.make_source(with_graph=False)
        git(src, "tag", "-d", "v9.9.9")
        git(src, "tag", "spec/foo/v1")
        target = self.tmp / "target"
        init_repo(target)
        r = subprocess.run([sys.executable, str(src / "scripts/standards.py"),
                            "install", str(target)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("HEAD is not a release tag", r.stderr)

    def test_ignored_files_are_not_vendored(self):
        src = self.make_source(with_graph=False)
        put(src / ".git/info/exclude", ".DS_Store\n")
        put(src / "standards/.DS_Store", "junk")
        dest = self.install(src)
        self.assertFalse((dest / ".DS_Store").exists())
        lock = json.loads((dest / "lock.json").read_text())
        self.assertNotIn(".DS_Store", lock["files"])
        self.assertIn("README.md", lock["files"])

    def test_consumer_check_end_to_end(self):
        dest = self.install(self.make_source(with_graph=False))
        target = dest.parent
        put(target / "standards.toml",
            'schema = 1\n\n[repository]\nprofiles = ["cli"]\n\n'
            '[approval]\nmode = "owner"\n')

        def check():
            r = subprocess.run([sys.executable, str(dest / "standards.py"), "check"],
                               capture_output=True, text=True)
            return r.returncode, r.stdout

        code, out = check()
        for bad in ("modified:", "stale:", "standards.toml invalid"):
            self.assertNotIn(bad, out)
        if "bundle lint" not in out:  # standards/ may be mid-edit upstream
            self.assertEqual(code, 0, out)
            self.assertIn(": ok", out)
        # Local edit of a vendored file.
        readme = dest / "README.md"
        original = readme.read_text(encoding="utf-8")
        put(readme, original + "\nlocal edit\n")
        code, out = check()
        self.assertEqual(code, 1, out)
        self.assertIn("modified: .standards/README.md; fix: reinstall a release", out)
        self.assertIn("FAILED (vendored files modified", out)
        put(readme, original)
        # Stale generated view.
        skill = target / ".agents/skills/s-security/SKILL.md"
        put(skill, skill.read_text(encoding="utf-8") + "\nedited\n")
        code, out = check()
        self.assertEqual(code, 1, out)
        self.assertIn("stale: .agents/skills/s-security/SKILL.md", out)
        self.assertIn("generated views stale", out)
        self.assertNotIn("modified:", out)
        # Invalid settings.
        put(skill, skill.read_text(encoding="utf-8").replace("\nedited\n", ""))
        put(target / "standards.toml", "schema = 2\n")
        code, out = check()
        self.assertEqual(code, 1, out)
        self.assertIn("standards.toml: schema: 2 is not 1", out)
        self.assertIn("standards.toml invalid", out)
        # sync refuses after a local edit of the bundle.
        put(readme, original + "x")
        r = subprocess.run([sys.executable, str(dest / "standards.py"), "sync"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("was edited; reinstall a release", r.stderr)

    def test_release_tag_is_the_highest_semver_tag_on_head(self):
        src = self.make_source(with_graph=False)
        git(src, "tag", "-a", "-m", "rc", "v9.9.9-rc.1")
        git(src, "tag", "-a", "-m", "alias", "v9")
        lock = json.loads((self.install(src) / "lock.json").read_text())
        self.assertEqual(lock["version"], "v9.9.9")

    def test_release_tag_pattern_is_semver(self):
        ok = ("v1.2.3", "v0.0.0", "v1.0.0-rc.1", "v1.0.0-0.3.7", "v1.0.0-x-y")
        bad = ("v1", "v01.2.3", "v1.2.3-", "v1.2.3-a..b", "v1.2.3-01", "v1.2.3\n")
        for tag in ok:
            self.assertTrue(standards.RELEASE_TAG.fullmatch(tag), tag)
        for tag in bad:
            self.assertFalse(standards.RELEASE_TAG.fullmatch(tag), tag)

    def test_ignored_file_in_vendored_bundle_is_not_a_modification(self):
        dest = self.install(self.make_source(with_graph=False))
        target = dest.parent
        put(target / "standards.toml",
            'schema = 1\n\n[repository]\nprofiles = ["cli"]\n')
        put(target / ".gitignore", ".DS_Store\n")
        put(dest / ".DS_Store", "junk")
        r = subprocess.run([sys.executable, str(dest / "standards.py"), "check"],
                           capture_output=True, text=True)
        self.assertNotIn("modified:", r.stdout)
        put(dest / "extra.md", "x\n")
        r = subprocess.run([sys.executable, str(dest / "standards.py"), "check"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("modified: .standards/extra.md", r.stdout)
        self.assertNotIn(".DS_Store", r.stdout)

    def test_missing_settings_is_reported_as_missing(self):
        dest = self.install(self.make_source(with_graph=False))
        r = subprocess.run([sys.executable, str(dest / "standards.py"), "check"],
                           capture_output=True, text=True)
        self.assertIn("FAILED (standards.toml missing)", r.stdout)

    def test_install_without_git_graph(self):
        dest = self.install(self.make_source(with_graph=False))
        self.assertFalse((dest / "git-graph.py").exists())
        self.assertTrue((dest / "standards.py").is_file())


# ---------- command line ----------

class CliTest(unittest.TestCase):
    def run_script(self, *args):
        return subprocess.run([sys.executable, str(SCRIPTS / "standards.py"), *args],
                              capture_output=True, text=True)

    def test_no_arguments_is_a_usage_error_on_stderr(self):
        r = self.run_script()
        self.assertEqual(r.returncode, 2)
        self.assertEqual(r.stdout, "")
        self.assertTrue(r.stderr.rstrip().splitlines()[-1].startswith("error:"),
                        r.stderr)

    def test_help_opens_with_examples(self):
        r = self.run_script("--help")
        self.assertEqual(r.returncode, 0)
        self.assertTrue(r.stdout.startswith("examples:"), r.stdout[:80])
        self.assertIn("Python 3.11", r.stdout)

    def test_unknown_command_and_bad_base(self):
        self.assertEqual(self.run_script("frobnicate").returncode, 2)
        self.assertEqual(self.run_script("check-specs", "--base=").returncode, 2)
        self.assertEqual(self.run_script("install").returncode, 2)
        self.assertEqual(self.run_script("install", "a", "b").returncode, 2)

    def test_double_dash_ends_options(self):
        r = self.run_script("install", "--", "-h-not-an-option")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("is not a directory", r.stderr)

    def test_double_dash_for_every_command(self):
        for args in (("check-specs", "--"), ("--", "check-specs"),
                     ("check-specs", "--base", "HEAD", "--")):
            r = self.run_script(*args)
            self.assertEqual(r.returncode, 0, (args, r.stdout, r.stderr))
        r = self.run_script("check-specs", "--", "extra")
        self.assertEqual(r.returncode, 2)
        self.assertIn("unexpected operands extra", r.stderr)


if __name__ == "__main__":
    unittest.main()
