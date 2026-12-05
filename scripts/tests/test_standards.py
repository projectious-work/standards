# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Tests for scripts/standards.py (stdlib unittest, temporary directories).

Run: python3 -m unittest discover -s scripts/tests -p 'test_standards.py' -v
"""
import contextlib, datetime, importlib.util, io, json, os, shutil, subprocess
import sys, tempfile, time, unittest
from pathlib import Path
from unittest import mock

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


# ---------- YAML subset ----------

ROADMAP = """schemaVersion: 1   # comment
groups:
  - id: onboarding
    title: "First-run: experience"
    items:
      - id: RM-12
        title: Guided first upload
        summary: New users upload and classify
          their first document.
        status: released
        release: v2.4.0
        issues: [PROJ-101, 'PROJ-102']
        specs:
        - guided-first-upload@v1
        devNote: docs/dev-notes/RM-12-guided-first-upload.md
      - id: RM-13
        title: Bulk import
        summary: Users import a folder.
        status: idea
        dependencies: [RM-12]
        target: 2.6.0
"""


class YamlSubsetTest(unittest.TestCase):
    def test_roadmap_shape(self):
        data = standards.load_yaml_subset(ROADMAP)
        self.assertEqual(data["schemaVersion"], 1)
        group = data["groups"][0]
        self.assertEqual(group["title"], "First-run: experience")
        first, second = group["items"]
        self.assertEqual(first["summary"],
                         "New users upload and classify their first document.")
        self.assertEqual(first["issues"], ["PROJ-101", "PROJ-102"])
        self.assertEqual(first["specs"], ["guided-first-upload@v1"])
        self.assertEqual(second["target"], "2.6.0")
        self.assertEqual(second["dependencies"], ["RM-12"])

    def test_scalars(self):
        data = standards.load_yaml_subset(
            "a: 1\nb: 1.5\nc: true\nd: ~\ne: 2026-01-02\nf: 'it''s'\n"
            "g: \"x\\ty\"\nh: []\ni: a # comment\nj: a#b\nk:\n")
        self.assertEqual(data, {"a": 1, "b": 1.5, "c": True, "d": None,
                                "e": datetime.date(2026, 1, 2), "f": "it's",
                                "g": "x\ty", "h": [], "i": "a", "j": "a#b",
                                "k": None})

    def test_unsupported_and_invalid(self):
        for text in ("a: &x 1\n", "a: |\n  text\n", "a: {b: 1}\n",
                     "a: 1\n   b: 2\n", "a:\n\t- 1\n",
                     # PyYAML reads these differently or rejects them
                     "a:\n  - - x\n    - y\n", "a: [x, ]\n", "a: [x,,y]\n",
                     "a:\tb\n", "a: b\t# c\n", "a: b\tc\n", "a: -\n",
                     "a: <<\n", "x: 0x1F\n", "x: 010\n", "x: 00\n",
                     "x: 0b101\n", "x: 1_000\n", "x: .inf\n", "x: .nan\n",
                     "x: 1:30\n", "x: 2026-03-01T10:00:00Z\n",
                     "x: 2026-02-30\n", "a: x # c\n  y\n",
                     "a:\n  - x\n    # c\n    y\n"):
            with self.assertRaises(standards.YamlSubsetError, msg=text):
                standards.load_yaml_subset(text)

    def test_yaml11_scalars_match_pyyaml(self):
        data = standards.load_yaml_subset(
            "a: yes\nb: On\nc: no\nd: OFF\ne: -.5\nf: .5\ng: 1.5e3\n"
            "h: 1.5e+3\ni: 2026-3-1\nj: +1\nk: 01.5\nl: 2.6.0\nm: y\n")
        self.assertEqual(data, {"a": True, "b": True, "c": False, "d": False,
                                "e": "-.5", "f": 0.5, "g": "1.5e3",
                                "h": 1500.0, "i": "2026-3-1", "j": 1,
                                "k": 1.5, "l": "2.6.0", "m": "y"})

    def test_duplicate_key_is_an_error(self):
        for text in ("a: 1\na: 2\n", "a:\n  - b: 1\n    b: 2\n"):
            with self.assertRaises(standards.YamlDuplicateKeyError, msg=text):
                standards.load_yaml(text, subset=True)

    def test_byte_order_mark(self):
        self.assertEqual(standards.load_yaml_subset("\ufeffa: b\n"), {"a": "b"})
        self.assertEqual(standards.load_toml('\ufeffa = "b"\n'), {"a": "b"})

    @unittest.skipUnless(importlib.util.find_spec("yaml"), "needs PyYAML")
    def test_pyyaml_rejects_duplicate_keys(self):
        with self.assertRaises(standards.YamlDuplicateKeyError):
            standards.load_yaml("a:\n  b: 1\n  b: 2\n")
        self.assertEqual(standards.load_yaml(
            "x: &a {b: 1}\ny:\n  <<: *a\n  c: 2\n")["y"], {"b": 1, "c": 2})
        self.assertEqual(standards.load_yaml("\ufeffa: [1, 2]\n"), {"a": [1, 2]})


# ---------- repository checks ----------

class RepositoryChecksTest(TempDir):
    BUNDLE = REPO / "standards"

    def setUp(self):
        super().setUp()
        self.repo = self.tmp / "repo"
        init_repo(self.repo)

    def spec(self, ref, status):
        slug, n = ref.split("@v")
        put(self.repo / f"docs/specs/{slug}/v{n}/SPEC.toml",
            f'slug = "{slug}"\nversion = {n}\nstatus = "{status}"\n')

    def roadmap(self, text):
        put(self.repo / "roadmap.yaml", text)
        problems, warnings = [], []
        ids = standards.check_roadmap(self.repo, self.BUNDLE, problems, warnings)
        return problems, warnings, ids

    def assertHas(self, items, text):
        self.assertTrue(any(text in x for x in items), f"{text!r} not in {items}")

    def test_valid_roadmap(self):
        self.spec("guided-first-upload@v1", "frozen")
        put(self.repo / "docs/dev-notes/RM-12-guided-first-upload.md", "# N\n")
        problems, warnings, ids = self.roadmap(ROADMAP)
        self.assertEqual((problems, warnings), ([], []))
        self.assertEqual(ids, {"RM-12", "RM-13"})

    def test_no_roadmap_is_not_checked(self):
        self.assertIsNone(standards.check_roadmap(self.repo, self.BUNDLE, [], []))

    def test_roadmap_reference_rules(self):
        self.spec("guided-first-upload@v1", "draft")
        text = (ROADMAP.replace("dependencies: [RM-12]", "dependencies: [RM-99]")
                + "      - id: RM-12\n        title: T\n        summary: S\n"
                  "        status: idea\n")
        problems, _, _ = self.roadmap(text)
        self.assertHas(problems, "items[2].id: 'RM-12' is also")
        self.assertHas(problems, "'RM-99' is not an item ID")
        self.assertHas(problems, "RM-12-guided-first-upload.md does not exist")
        self.assertHas(problems, "guided-first-upload@v1 is not frozen")
        self.spec("guided-first-upload@v1", "frozen")
        problems, _, _ = self.roadmap(ROADMAP.replace("@v1", "@v2"))
        self.assertHas(problems, "guided-first-upload@v2 does not resolve")

    def test_roadmap_schema_rules(self):
        text = ("schemaVersion: 1\ngroups:\n  - id: g\n    title: G\n    items:\n"
                "      - id: A\n        title: T\n        summary: S\n"
                "        status: released\n        specs: [x@v1]\n"
                "      - id: B\n        title: T\n        summary: S\n"
                "        status: cancelled\n"
                "      - id: C\n        title: T\n        summary: S\n"
                "        status: cancelled\n        decisions: [ADR-0001]\n"
                "      - id: D\n        title: T\n        summary: S\n"
                "        status: shipped\n"
                "      - id: E\n        title: T\n        summary: S\n"
                "        status: in_progress\n")
        problems, _, ids = self.roadmap(text)
        self.assertIsNone(ids)
        self.assertHas(problems, "items[0]: missing required key 'release' "
                                 "(because status is 'released')")
        self.assertHas(problems, "items[1]: missing required key 'rationale'")
        self.assertFalse(any("items[2]" in p for p in problems), problems)
        self.assertHas(problems, "items[3].status: 'shipped' is not allowed")
        self.assertHas(problems, "items[4]: missing required key 'specs'")
        self.assertTrue(all(p.endswith("(RMP-041)") for p in problems), problems)

    def test_roadmap_outside_subset_warns(self):
        with mock.patch.dict(sys.modules, {"yaml": None}):  # no PyYAML
            problems, warnings, _ = self.roadmap("schemaVersion: &v 1\n")
        self.assertEqual(problems, [])
        self.assertHas(warnings, "roadmap.yaml: not validated")

    @unittest.skipUnless(importlib.util.find_spec("yaml"), "needs PyYAML")
    def test_roadmap_with_pyyaml(self):
        problems, warnings, _ = self.roadmap("schemaVersion: &v 1\n")
        self.assertEqual(warnings, [])
        self.assertHas(problems, "missing required key 'groups'")
        problems, _, _ = self.roadmap("schemaVersion: 1\nschemaVersion: 1\n")
        self.assertHas(problems, "duplicate key 'schemaVersion'")

    def test_roadmap_duplicate_key_and_bom(self):
        with mock.patch.dict(sys.modules, {"yaml": None}):
            problems, warnings, _ = self.roadmap(
                "schemaVersion: 1\ngroups: []\ngroups: []\n")
            self.assertEqual(warnings, [])
            self.assertHas(problems, "not valid YAML (line 3: duplicate key "
                                     "'groups')")
            self.assertEqual(self.roadmap("\ufeffschemaVersion: 1\ngroups: []\n"),
                             ([], [], set()))

    ITEM = ("schemaVersion: 1\ngroups:\n  - id: g\n    title: G\n    items:\n"
            "      - id: A\n        title: T\n        summary: S\n")

    def test_roadmap_cancelled_needs_a_reason(self):
        for extra, ok in (("decisions: []\n", False),
                          ("decisions: [ADR-0001]\n", True),
                          ("rationale: '  '\n", False),
                          ("rationale: Superseded by B.\n", True)):
            problems, _, _ = self.roadmap(self.ITEM + "        status: cancelled\n"
                                          "        " + extra)
            self.assertEqual(not problems, ok, (extra, problems))

    def test_roadmap_target_and_issues(self):
        idea = self.ITEM + "        status: idea\n        "
        problems, _, _ = self.roadmap(idea + "target: 2.6\n")
        self.assertHas(problems, 'target: 2.6 is not a string; fix: quote it '
                                 'as written, for example "2.6"')
        problems, _, _ = self.roadmap(idea + "target: 2026-03-01\n")
        self.assertHas(problems, 'fix: quote it: "2026-03-01"')
        self.assertEqual(self.roadmap(idea + "target: '2.6'\n")[0], [])
        self.assertEqual(self.roadmap(idea + "issues: [123, PROJ-1]\n")[0], [])
        problems, _, _ = self.roadmap(idea + "issues: [0, true, '']\n")
        self.assertEqual(len(problems), 3, problems)

    def test_roadmap_paths_outside_repository(self):
        outside = self.tmp / "outside"
        put(outside / "note.md", "# N\n")
        put(outside / "v1/SPEC.toml", 'status = "frozen"\n')
        (self.repo / "docs/dev-notes").mkdir(parents=True)
        (self.repo / "docs/specs").mkdir(parents=True)
        os.symlink(outside / "note.md", self.repo / "docs/dev-notes/A-x.md")
        os.symlink(outside, self.repo / "docs/specs/s")
        problems, _, _ = self.roadmap(
            self.ITEM + "        status: done\n        specs: [s@v1]\n"
            "        devNote: docs/dev-notes/A-x.md\n")
        self.assertHas(problems, "devNote: docs/dev-notes/A-x.md resolves "
                                 "outside the repository")
        self.assertHas(problems, "specs: s@v1 resolves outside the repository")

    def test_harness_pointer_symlink_and_encoding(self):
        put(self.repo / "AGENTS.md", "# Project\n")
        os.symlink("AGENTS.md", self.repo / "CLAUDE.md")
        (self.repo / "GEMINI.md").write_bytes(b"see AGENTS.md \xff\n")
        put(self.tmp / "elsewhere.md", "AGENTS.md\n")
        os.symlink(self.tmp / "elsewhere.md", self.repo / ".cursorrules")
        problems = []
        standards.check_harness_pointers(self.repo, problems)
        self.assertEqual(sorted(problems), [
            ".cursorrules: " + standards.OUTSIDE,
            "GEMINI.md: " + standards.NOT_UTF8])

    def test_ticket_references(self):
        for text, ok in (("#12", True), ("PROJ-7", True), ("AB1-2", True),
                         ("https://x.example/1", True), ("UTF-8", False),
                         ("ISO-27001", False), ("A-1", False), ("later", False),
                         ("UTF-8, PROJ-7", True)):
            self.assertEqual(standards.has_ticket(text), ok, text)

    def test_todo_limit_and_speed(self):
        marker = "TO" + "DO"
        put(self.repo / "a.py", f"x\n# {marker}(UTF-8): y\n" * 25)
        warnings = []
        standards.check_todos(self.repo, [], warnings)
        self.assertEqual(len(warnings), standards.TODO_LIMIT + 1)
        self.assertEqual(warnings[0].split(": ")[0], "a.py:2")
        self.assertEqual(warnings[19].split(": ")[0], "a.py:40")
        self.assertEqual(warnings[-1], f"... and 5 more {marker}/FIX{'ME'} "
                                       "markers without a ticket")
        put(self.repo / "a.py", f"{marker}: x\n" * 120_000)
        start = time.monotonic()
        standards.check_todos(self.repo, [], [])
        self.assertLess(time.monotonic() - start, 2.0)

    def test_workflows_pointers_agents_and_markers(self):
        put(self.repo / ".github/workflows/ci.yml", "on: push\n")
        put(self.repo / "CLAUDE.md", "# Claude\n\nRead the instructions.\n")
        put(self.repo / "GEMINI.md", "See [AGENTS.md](AGENTS.md).\n")
        put(self.repo / "standards.toml", "schema = 1\n")
        marker = "TO" + "DO"
        put(self.repo / "src/a.py", f"# {marker}: later\n# {marker}(#12): ok\n"
            f"# FIX{'ME'}(PROJ-7) ok\n# rules for {marker}/FIX{'ME'} markers\n")
        put(self.repo / "vendor/b.py", f"# {marker} excluded\n")
        problems, warnings = standards.check_repository(
            self.repo, self.BUNDLE, ["vendor"])
        self.assertHas(problems, ".github/workflows/: exists")
        self.assertHas(problems, "(VER-002)")
        self.assertHas(problems, "CLAUDE.md: harness pointer file does not link")
        self.assertFalse(any(p.startswith("GEMINI.md") for p in problems), problems)
        self.assertHas(warnings, "no [agents] table")
        self.assertHas(warnings, f"src/a.py:1: {marker} without a ticket")
        self.assertEqual(len([w for w in warnings if "without a ticket" in w]), 1,
                         warnings)

    def test_clean_repository(self):
        put(self.repo / "standards.toml",
            'schema = 1\n[agents]\nai_services = []\n')
        self.assertEqual(standards.check_repository(self.repo, self.BUNDLE, []),
                         ([], []))

    DESIGN = ("# Design\n\n## Overview\n\nBrand version: v2.1.1\n\n"
              + "".join(f"## {s}\n\nText.\n\n"
                        for s in standards.DESIGN_SECTIONS[1:]))

    def design(self, settings, text=None, name="DESIGN.md"):
        put(self.repo / "standards.toml", "schema = 1\n" + settings)
        if text is not None:
            put(self.repo / name, text)
        problems, warnings = [], []
        standards.check_design(self.repo, problems, warnings)
        return problems, warnings

    def test_design_not_required_without_ui_or_table(self):
        self.assertEqual(self.design('[repository]\nprofiles = ["cli"]\n'),
                         ([], []))

    def test_design_valid(self):
        ui = '[repository]\nprofiles = ["ui"]\n'
        self.assertEqual(self.design(ui, self.DESIGN), ([], []))
        table = ('[repository]\nprofiles = ["documentation"]\n'
                 '[design]\nfile = "docs/design.md"\nbrand = "v2.1.1"\n')
        text = self.DESIGN.replace("Brand version: v2.1.1\n", "")
        self.assertEqual(self.design(table, text, "docs/design.md"), ([], []))

    def test_design_missing_file(self):
        problems, _ = self.design('[repository]\nprofiles = ["ui"]\n')
        self.assertEqual(problems, ["DESIGN.md: product design file missing; "
                                    "fix: create it with the sections of "
                                    "UID-012 (UID-010)"])
        problems, _ = self.design('[repository]\nprofiles = ["cli"]\n'
                                  '[design]\nfile = "ui/DESIGN.md"\n')
        self.assertHas(problems, "ui/DESIGN.md: product design file missing")

    def test_design_sections_and_brand(self):
        ui = '[repository]\nprofiles = ["ui"]\n'
        text = self.DESIGN.replace("## Motion\n", "## Animation\n")
        problems, _ = self.design(ui, text)
        self.assertEqual(problems, ["DESIGN.md: missing sections Motion; fix: "
                                    "add them as level-2 headings (UID-012)"])
        text = self.DESIGN.replace("## Layout\n", "## X\n").replace(
            "## Known gaps\n", "## Known gaps\n\n## Layout\n")
        problems, _ = self.design(ui, text)
        self.assertHas(problems, "DESIGN.md: sections out of order")
        fenced = "```\n## Overview\n```\n" + self.DESIGN.replace(
            "## Overview\n", "## Intro\n")
        problems, _ = self.design(ui, fenced)
        self.assertHas(problems, "missing sections Overview")
        problems, _ = self.design(ui, self.DESIGN.replace(
            "Brand version: v2.1.1\n", ""))
        self.assertHas(problems, "DESIGN.md: no brand version recorded")
        problems, _ = self.design(ui + '[design]\nbrand = "v3.0.0"\n',
                                  self.DESIGN)
        self.assertHas(problems, "brand version v2.1.1 differs from "
                                 "design.brand 'v3.0.0'")

    def test_design_outside_repository_and_encoding(self):
        ui = '[repository]\nprofiles = ["ui"]\n'
        put(self.tmp / "DESIGN.md", self.DESIGN)
        os.symlink(self.tmp / "DESIGN.md", self.repo / "DESIGN.md")
        problems, _ = self.design(ui)
        self.assertEqual(problems, ["DESIGN.md: " + standards.OUTSIDE])
        (self.repo / "DESIGN.md").unlink()
        (self.repo / "DESIGN.md").write_bytes(b"\xff")
        problems, _ = self.design(ui)
        self.assertEqual(problems, ["DESIGN.md: " + standards.NOT_UTF8])

    def test_design_color_literals_warn(self):
        text = self.DESIGN.replace("## Tokens\n\nText.\n", (
            "## Tokens\n\nAccent is #e05232, focus #FFF, rgb(0, 0, 0) and\n"
            "hsla(0, 0%, 0%, .5). Not colors: #123, [link](#abc), &#123;.\n"))
        problems, warnings = self.design('[repository]\nprofiles = ["ui"]\n',
                                         text)
        self.assertEqual(problems, [])
        self.assertEqual([w.split(" color literal ")[1].split(";")[0]
                          for w in warnings],
                         ["#e05232", "#FFF", "rgb(", "hsla("])
        self.assertHas(warnings, "DESIGN.md:9: color literal #e05232")

    def test_design_settings_schema(self):
        schema = json.loads((self.BUNDLE / standards.SETTINGS_SCHEMA).read_text())
        base = {"schema": 1, "repository": {"profiles": ["ui"]}}
        for design, ok in (({}, True), ({"file": "docs/DESIGN.md",
                                         "brand": "v2.1.1"}, True),
                           ({"file": "/etc/DESIGN.md"}, False),
                           ({"file": "C:/DESIGN.md"}, False),
                           ({"file": "c:DESIGN.md"}, False),
                           ({"file": "../DESIGN.md"}, False),
                           ({"file": "a/../DESIGN.md"}, False),
                           ({"file": "DESIGN.txt"}, False),
                           ({"brand": "2.1"}, False),
                           ({"colors": {}}, False)):
            errors = []
            standards.validate({**base, "design": design}, schema, schema,
                               [], errors)
            self.assertEqual(not errors, ok, (design, errors))

    def test_duplicate_rule_warning(self):
        rule = "Every release ships an SBOM, checksums, and a signature for each artifact"
        put(self.tmp / "b/a.md", f"# A\n\n- **AAA-001** {rule}.\n"
            "- **AAA-002** Something entirely different about logging levels here.\n"
            + BRIEFING)
        put(self.tmp / "b/b.md", f"# B\n\n- **BBB-001** {rule}\n  always.\n"
            "\n## Agent briefing\n\n> " + rule + "\n")
        warnings = []
        standards.lint_duplicates(self.tmp / "b", warnings)
        self.assertEqual(warnings, ["a.md:3: rule AAA-001 repeats BBB-001 "
                                    "(b.md:3); fix: keep one owner and "
                                    "reference it by ID"])

    def test_iso_mapping_warns_on_retired_ids(self):
        put(self.tmp / "b/README.md", README)
        put(self.tmp / "b/a.md", "# A\n\n- **AAA-001** One; maps `BBB-002`.\n"
            + BRIEFING)
        put(self.tmp / "b/b.md", "# B\n\n- **BBB-001** Rule.\n" + BRIEFING
            + "\n## Retired rules\n\n- BBB-002: retired in v3.0.0; BBB-001\n")
        old = standards.ISO_MAPPING
        standards.ISO_MAPPING = "a.md"
        self.addCleanup(setattr, standards, "ISO_MAPPING", old)
        warnings = []
        problems = standards.lint_bundle(self.tmp / "b", warnings)[0]
        self.assertEqual(problems, [])
        self.assertTrue(any("a.md:3: maps retired rule BBB-002" in w
                            for w in warnings), warnings)


class RecordsTest(TempDir):
    def setUp(self):
        super().setUp()
        self.repo = self.tmp / "repo"
        init_repo(self.repo)

    def test_adr_names_and_numbers(self):
        for name in ("0001-use-postgres.md", "0002-queue.md", "0002-other.md",
                     "3-bad.md", "README.md"):
            put(self.repo / "docs/adrs" / name, "# ADR\n")
        errors = []
        found = standards.adr_numbers(self.repo, errors)
        self.assertEqual(set(found), {"0001", "0002"})
        self.assertTrue(any("0002-queue.md: number 0002 is also used" in e
                            for e in errors), errors)
        self.assertTrue(any("3-bad.md: not named NNNN-<slug>.md" in e
                            for e in errors), errors)
        self.assertEqual(len(errors), 2, errors)

    def test_spec_decisions_resolve(self):
        v = {"where": "docs/specs/x/v1",
             "meta": {"decisions": ["ADR-0001", "ADR-0009", "adr-1"]}}
        errors = []
        standards.check_decisions(v, {"0001": "0001-a.md"}, errors)
        self.assertEqual(len(errors), 2, errors)
        self.assertIn("decision ADR-0009 has no docs/adrs/0009-<slug>.md", errors[0])
        self.assertIn("decision 'adr-1' is not 'ADR-NNNN'", errors[1])

    def test_dev_note_names_and_headings(self):
        notes = self.repo / "docs/dev-notes"
        put(notes / "RM-12-guided-upload.md",
            "# Note\n\n## 2026-01-02 Start\n\n## 2026-01-01 Earlier\n\n"
            "## Summary\n\n```\n## not a heading\n```\n")
        put(notes / "2026-02-30-bad-date.md", "# Note\n")
        put(notes / "2026-02-03-fix-login.md", "# Note\n\n## 2026-02-03 Start\n")
        put(notes / "Notes.md", "# Note\n")
        put(notes / "README.md", "# Index\n")
        errors = []
        standards.check_dev_notes(self.repo, {"RM-12"}, errors)
        self.assertEqual(sorted(errors), sorted([
            "docs/dev-notes/2026-02-30-bad-date.md: not named <roadmap-id>-"
            "<slug>.md or <YYYY-MM-DD>-<slug>.md; fix: rename it (RMP-037)",
            "docs/dev-notes/Notes.md: not named <roadmap-id>-<slug>.md or "
            "<YYYY-MM-DD>-<slug>.md; fix: rename it (RMP-037)",
            "docs/dev-notes/RM-12-guided-upload.md:5: entry 2026-01-01 comes "
            "after 2026-01-02; fix: add entries newest last and never reorder "
            "them (RMP-038)",
            "docs/dev-notes/RM-12-guided-upload.md:7: heading is not "
            "'## YYYY-MM-DD <topic>'; fix: date the entry (RMP-038)"]))
        errors = []
        standards.check_dev_notes(self.repo, set(), errors)
        self.assertTrue(any("RM-12-guided-upload.md: not named" in e
                            for e in errors), errors)
        errors = []
        standards.check_dev_notes(self.repo, None, errors)
        self.assertFalse(any("not named" in e for e in errors), errors)

    def test_dev_notes_encoding_and_symlinks(self):
        notes = self.repo / "docs/dev-notes"
        notes.mkdir(parents=True)
        (notes / "2026-01-01-bytes.md").write_bytes(b"## \xff\n")
        put(self.tmp / "secret.md", "## x\n")
        os.symlink(self.tmp / "secret.md", notes / "2026-01-02-link.md")
        errors = []
        standards.check_dev_notes(self.repo, set(), errors)
        self.assertEqual(errors, [
            "docs/dev-notes/2026-01-01-bytes.md: " + standards.NOT_UTF8,
            "docs/dev-notes/2026-01-02-link.md: " + standards.OUTSIDE])

    def test_handover_on_unknown_branch_warns(self):
        put(self.repo / "README.md", "# R\n")
        commit_all(self.repo)
        git(self.repo, "checkout", "-q", "--detach")
        put(self.repo / standards.HANDOVER, "# Handover\n")
        for base in (None, "main"):
            errors, warnings = [], []
            standards.check_handover(self.repo, base, errors, warnings)
            self.assertEqual(errors, [], base)
            self.assertHas(warnings, "present on an unknown branch")
        plain = self.tmp / "plain"
        put(plain / standards.HANDOVER, "# Handover\n")
        errors, warnings = [], []
        standards.check_handover(plain, None, errors, warnings)
        self.assertEqual(errors, [])
        self.assertHas(warnings, "present on an unknown branch")

    def assertHas(self, items, text):
        self.assertTrue(any(text in x for x in items), f"{text!r} not in {items}")

    def test_roadmap_ids_for_dev_notes(self):
        self.assertEqual(standards.roadmap_ids(self.repo), set())
        put(self.repo / "roadmap.yaml", ROADMAP)
        self.assertEqual(standards.roadmap_ids(self.repo), {"RM-12", "RM-13"})

    def test_handover_never_reaches_main(self):
        put(self.repo / "README.md", "# R\n")
        commit_all(self.repo)
        git(self.repo, "checkout", "-q", "-b", "feat/x")
        put(self.repo / standards.HANDOVER, "# Handover\n")
        commit_all(self.repo, "pause")
        errors, warnings = [], []
        standards.check_handover(self.repo, "main", errors, warnings)
        self.assertEqual(errors, [])
        self.assertTrue(any("present on feat/x" in w for w in warnings), warnings)
        git(self.repo, "checkout", "-q", "main")
        git(self.repo, "merge", "-q", "feat/x")
        errors, warnings = [], []
        standards.check_handover(self.repo, None, errors, warnings)
        self.assertTrue(any("present on main" in e for e in errors), errors)
        git(self.repo, "checkout", "-q", "-b", "feat/y")
        git(self.repo, "rm", "-q", standards.HANDOVER)
        errors, warnings = [], []
        standards.check_handover(self.repo, "main", errors, warnings)
        self.assertEqual(warnings, [])
        self.assertTrue(any("present at main" in e for e in errors), errors)

    def test_check_specs_reports_records(self):
        put(self.repo / "docs/dev-notes/notes.md", "# N\n")
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as cm:
            standards.cmd_check_specs(self.repo, None)
        self.assertEqual(cm.exception.code, 1)
        self.assertIn("docs/dev-notes/notes.md: not named", out.getvalue())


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

    def test_procedure_rewrites_relative_links(self):
        bundle = self.tmp / "b"
        put(bundle / "x.md", "# X\n\n## S\n\nSee [other](other.md#part), "
            "[below](#t), and [site](https://example.org/a).\n\n### T\n\n"
            "- **X-001** Read [y](y.md).\n")
        text = standards.procedure_text(bundle, ".standards/", "s-x", "d",
                                        "x.md", "S", "T")
        self.assertIn("other (`.standards/other.md#part`)", text)
        self.assertIn("See other", text)
        self.assertIn(", below, and", text)
        self.assertIn("[site](https://example.org/a)", text)
        self.assertIn("Read y (`.standards/y.md`)", text)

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
