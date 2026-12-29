# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Tests of the command release-tag (feature specification
standards-release-tag@v2), in temporary repositories."""
import shutil, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import REPO, SCRIPTS, commit_all, git, init_repo, run, standards

HEAD = "# Changelog\n\n## [Unreleased]\n"
OK = ("--approver", "Dana", "--channel", "PR 7")


def entry(version, body="- Added: a thing.\n", date=" - 2026-01-02"):
    return f"\n## [{version}]{date}\n\n### Added\n\n{body}"


class Repo:
    """A repository with the tool and a release v1.0.0 on main."""

    def __init__(self, path):
        self.path = path
        init_repo(path)
        (path / "scripts").mkdir()
        shutil.copy2(SCRIPTS / "standards.py", path / "scripts/standards.py")
        self.write("app.txt", "one\n")
        self.log = entry("1.0.0")
        self.write("CHANGELOG.md", HEAD + self.log)
        commit_all(path, "chore(release): v1.0.0")
        git(path, "tag", "-a", "-m", "v1.0.0", "v1.0.0")

    def write(self, name, text):
        (self.path / name).write_text(text)

    def git(self, *args):
        return git(self.path, *args).stdout.strip()

    def release(self, version, line="main", files=None, log=None, title=None):
        """Release branch and squash merge; the branch stays as release/<version>."""
        self.git("switch", "-q", line)
        self.git("switch", "-q", "-c", f"release/{version}")
        self.log = (entry(version[1:]) if log is None else log) + self.log
        self.write("CHANGELOG.md", HEAD + self.log)
        for name, text in (files or {}).items():
            self.write(name, text)
        commit_all(self.path, "prepare")
        self.git("switch", "-q", line)
        self.git("merge", "-q", "--squash", f"release/{version}")
        commit_all(self.path, title or f"chore(release): {version} (#7)")
        return self.git("rev-parse", "HEAD")

    def change(self, name="app.txt", text="two\n", title="feat: more"):
        self.write(name, text)
        commit_all(self.path, title)

    def tag(self, version, *args, approved=None, record=OK, env=None):
        return run(self.path / "scripts/standards.py", "release-tag", version,
                   "--approved", approved or f"release/{version}", *record, *args,
                   cwd=self.path, env=env)


class RepoTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.repo = Repo(self.tmp / "repo")

    def passes(self, r):
        self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout + r.stderr)
        return r.stdout

    def fails(self, r, *texts, version="v1.1.0"):
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        for text in texts:
            self.assertIn(text, r.stdout + r.stderr)
        self.assertNotIn(version, self.repo.git("tag").splitlines())


class ReleaseTagTest(RepoTest):
    def test_sets_an_annotated_tag_with_the_record(self):
        commit = self.repo.release("v1.1.0")
        self.repo.change()   # the release need not be the newest commit
        before = self.repo.git("status", "--porcelain")
        out = self.passes(self.repo.tag("v1.1.0"))
        self.assertIn(f"release: v1.1.0, commit {commit} on main", out)
        self.assertIn("version metadata: does not apply", out)
        self.assertTrue(out.endswith("v1.1.0: tag set in this clone\n"
                                     "next: git push origin refs/tags/v1.1.0\n"))
        self.assertEqual(self.repo.git("cat-file", "-t", "v1.1.0"), "tag")
        self.assertEqual(self.repo.git("rev-parse", "v1.1.0^{commit}"), commit)
        approved = self.repo.git("rev-parse", "release/v1.1.0")
        tree = self.repo.git("rev-parse", f"{commit}^{{tree}}")
        self.assertEqual(
            self.repo.git("for-each-ref", "--format=%(contents)", "refs/tags/v1.1.0"),
            f"v1.1.0\n\nRelease-line: main\nApproved-commit: {approved}\n"
            f"Approved-tree: {tree}\nApproved-by: Dana\nApproval-mode: owner\n"
            "Approval-channel: PR 7")
        self.assertEqual(self.repo.git("status", "--porcelain"), before)

    def test_check_sets_no_tag(self):
        self.repo.release("v1.1.0")
        self.assertIn("v1.1.0: ready, no tag set (--check)",
                      self.passes(self.repo.tag("v1.1.0", "--check")))
        self.assertEqual(self.repo.git("tag"), "v1.0.0")

    def test_existing_tag_is_never_moved(self):
        self.repo.release("v1.1.0")
        self.repo.git("tag", "v1.1.0", "v1.0.0")
        r = self.repo.tag("v1.1.0")
        self.assertEqual(r.returncode, 1)
        self.assertIn("the tag v1.1.0 exists", r.stdout)
        self.assertEqual(self.repo.git("rev-parse", "v1.1.0^{commit}"),
                         self.repo.git("rev-parse", "v1.0.0^{commit}"))

    def test_finds_only_the_exact_title_on_a_line(self):
        self.fails(self.repo.tag("v1.1.0", approved="main"), "no commit 'chore(release): "
                   "v1.1.0' on main")
        self.repo.release("v1.1.0", title="chore(release): v1.1.0 and more")
        self.fails(self.repo.tag("v1.1.0"), "no commit")
        self.repo.git("reset", "-q", "--hard", "HEAD~1")   # merged nowhere
        self.fails(self.repo.tag("v1.1.0"), "no commit")

    def test_remote_line_counts_when_there_is_one(self):
        clone = Repo.__new__(Repo)
        clone.path = self.tmp / "clone"
        git(self.tmp, "clone", "-q", str(self.repo.path), str(clone.path))
        clone.log = self.repo.log
        clone.release("v1.1.0")   # merged locally, not pushed
        r = clone.tag("v1.1.0")
        self.assertEqual(r.returncode, 1)
        self.assertIn("on origin/main; fix: merge the release branch", r.stdout)
        clone.git("push", "-q", "origin", "main:refs/heads/main2")
        clone.git("update-ref", "refs/remotes/origin/main", "main")
        self.assertIn("on origin/main", self.passes(clone.tag("v1.1.0")))
        self.assertIn("Release-line: main\n", clone.git("cat-file", "tag", "v1.1.0"))

    def test_tree_must_equal_the_approved_commit(self):
        self.repo.release("v1.1.0")
        self.repo.git("switch", "-q", "release/v1.1.0")
        self.repo.change()
        self.repo.git("switch", "-q", "main")
        self.fails(self.repo.tag("v1.1.0"), "approved tree: FAILED",
                   "differs from the approved commit", "in app.txt; fix:")
        self.fails(self.repo.tag("v1.1.0", approved="main"), "the release commit",
                   "itself; fix: name the approved head")
        for ref in ("nowhere", "--all"):
            self.fails(self.repo.tag("v1.1.0", approved=ref), "names no commit here")

    def test_merge_commit_is_refused(self):
        self.repo.release("v1.1.0")
        self.repo.git("reset", "-q", "--hard", "HEAD~1")
        self.repo.git("merge", "-q", "--no-ff", "-m", "chore(release): v1.1.0",
                      "release/v1.1.0")
        self.fails(self.repo.tag("v1.1.0"), "is a merge commit")

    def test_version_is_higher_than_every_release_before(self):
        self.repo.release("v0.9.0")
        self.fails(self.repo.tag("v0.9.0"), "v0.9.0 is not higher than v1.0.0",
                   "CHANGELOG.md: 1.0.0 stands below v0.9.0", version="v0.9.0")

    def test_changelog(self):
        cases = ((entry("1.1.0", date=""), "no valid date"),
                 (entry("1.1.0", date=" - 2026-13-01"), "no valid date"),
                 (entry("1.1.0", body=""), "the section of v1.1.0 is empty"),
                 ("", "has no section for v1.1.0"),
                 (entry("1.2.0") + entry("1.1.0"), "1.2.0 stands above v1.1.0"))
        base, log = self.repo.git("rev-parse", "main"), self.repo.log
        for text, cause in cases:
            with self.subTest(cause):
                self.repo.log = log
                self.repo.release("v1.1.0", log=text)
                self.fails(self.repo.tag("v1.1.0"), "changelog: FAILED", cause)
                self.repo.git("reset", "-q", "--hard", base)
                self.repo.git("branch", "-q", "-D", "release/v1.1.0")

    def test_version_metadata(self):
        self.repo.release("v1.1.0", files={
            "pyproject.toml": '[project]\nversion = "1.0.0"\n',
            "package.json": '{"version": "1.1.0"}', "Cargo.toml": "[workspace]\n"})
        self.fails(self.repo.tag("v1.1.0"),
                   "pyproject.toml states version 1.0.0, not 1.1.0")
        same = standards.same_version
        for name, value, version, expected in (
                ("pyproject.toml", "1.0.0rc1", "v1.0.0-rc.1", True),
                ("pyproject.toml", "1.0.0b2", "v1.0.0-beta.2", True),
                ("package.json", "1.0.0rc1", "v1.0.0-rc.1", False),
                ("Cargo.toml", "1.0.0-rc.1", "v1.0.0-rc.1", True)):
            self.assertEqual(same(name, value, version), expected, (name, value))

    def test_private_package_and_unreadable_file(self):
        self.repo.release("v1.1.0", files={
            "package.json": '{"private": true, "version": "0.0.0"}'})
        self.assertIn("version metadata: does not apply",
                      self.passes(self.repo.tag("v1.1.0")))
        self.repo.release("v1.2.0", files={"Cargo.toml": "= broken"})
        self.repo.release("v1.3.0", files={"package.json": "[" * 200000})
        self.fails(self.repo.tag("v1.3.0"), "package.json cannot be read", version="v1.3.0")
        self.fails(self.repo.tag("v1.2.0"), "Cargo.toml cannot be read",
                   version="v1.2.0")

    def test_release_commit_holds_only_changelog_and_metadata(self):
        self.repo.release("v1.1.0", files={"app.txt": "two\n", "VERSION": "1.1.0\n"})
        self.fails(self.repo.tag("v1.1.0"), "the release commit changes VERSION, app.txt")
        self.fails(self.repo.tag("v1.1.0", "--metadata", "VERSION"),
                   "the release commit changes app.txt;")
        self.passes(self.repo.tag("v1.1.0", "--metadata", "VERSION",
                                  "--metadata=app.txt"))

    def test_final_equals_its_last_candidate(self):
        self.repo.release("v1.1.0-rc.1")
        self.passes(self.repo.tag("v1.1.0-rc.1"))
        self.repo.change()
        self.repo.release("v1.1.0-rc.2")
        base = self.repo.release("v1.1.0")
        self.fails(self.repo.tag("v1.1.0"),
                   "the candidate v1.1.0-rc.2 was merged but has no tag here")
        self.passes(self.repo.tag("v1.1.0-rc.2"))
        self.assertIn("release candidate: ok",
                      self.passes(self.repo.tag("v1.1.0", "--check")))
        self.repo.git("reset", "-q", "--hard", f"{base}~1")
        self.repo.git("branch", "-q", "-D", "release/v1.1.0")
        self.repo.change(text="three\n")
        self.repo.release("v1.1.0", log="")
        self.fails(self.repo.tag("v1.1.0"), "v1.1.0 differs from v1.1.0-rc.2 in app.txt")

    def test_long_term_support_line(self):
        self.repo.git("branch", "lts/v1")
        self.repo.change()
        self.repo.release("v2.0.0")
        self.passes(self.repo.tag("v2.0.0"))
        self.repo.log = entry("1.0.0")
        self.repo.release("v1.0.1", line="lts/v1")
        out = self.passes(self.repo.tag("v1.0.1"))
        self.assertIn("on lts/v1", out)
        self.assertIn("version line: ok", out)
        self.repo.release("v3.0.0", line="lts/v1")
        self.fails(self.repo.tag("v3.0.0"), "v3.0.0 does not belong on lts/v1",
                   version="v3.0.0")

    def test_approver_of_second_person_mode(self):
        settings = '[approval]\nmode = "second-person"\napprovers = ["Kim"]\n'
        self.repo.change("standards.toml", settings, "chore: settings")
        self.repo.release("v1.1.0")
        self.fails(self.repo.tag("v1.1.0"), "Dana is not in approval.approvers")
        self.passes(self.repo.tag("v1.1.0", record=("--approver", "Kim",
                                                    "--channel", "review")))
        self.assertIn("Approval-mode: second-person",
                      self.repo.git("cat-file", "tag", "v1.1.0"))

    def test_settings_that_cannot_be_used(self):
        for text, cause in (("= x", "is not valid TOML"),
                            ('[approval]\nmode = "owner\\nApproved-by: Kim"\n',
                             "is none of owner, second-person, pre-approved")):
            self.repo.change("standards.toml", text, "chore: settings")
            self.repo.release("v1.1.0")
            self.fails(self.repo.tag("v1.1.0"), "approver: FAILED", cause)
            self.repo.git("reset", "-q", "--hard", "v1.0.0")
            self.repo.git("branch", "-q", "-D", "release/v1.1.0")
            self.repo.log = entry("1.0.0")

    def test_all_findings_appear_together(self):
        self.repo.release("v1.1.0", log="", files={"app.txt": "two\n"})
        self.fails(self.repo.tag("v1.1.0"), "has no section", "changes app.txt")

    def test_no_hook_runs_and_failures_of_git_are_reported(self):
        (self.repo.path / "hook").mkdir()
        hook = self.repo.path / "hook/reference-transaction"
        hook.write_text("#!/bin/sh\ntouch hooked\n")
        hook.chmod(0o755)
        commit_all(self.repo.path, "chore: hook")
        self.repo.release("v1.1.0")
        self.repo.git("config", "core.hooksPath", "hook")
        self.fails(self.repo.tag("v1.1.0", env={
            "GIT_COMMITTER_NAME": "", "GIT_COMMITTER_EMAIL": ""}), "git knows no name")
        self.repo.git("config", "gpg.program", "false")
        self.fails(self.repo.tag("v1.1.0", "--sign"), "git did not create the tag v1.1.0")
        self.passes(self.repo.tag("v1.1.0"))
        self.assertFalse((self.repo.path / "hooked").exists())

    def test_usage_errors(self):
        script = self.repo.path / "scripts/standards.py"
        full = ("--approved", "x", *OK)
        for args in ((), full, ("v1.1.0",), ("v1.1.0", "v1.2.0", *full),
                     ("1.1.0", *full), ("v1.1", *full), ("v1.1.0-x", *full),
                     ("v1.1.0-rc.0", *full), ("v1.1.0", *full, "--check", "--check"),
                     ("v1.1.0", *full, "--check=1"), ("v1.1.0", *full, "--force"),
                     ("v1.1.0", "--approved", "x", "--approver", "", "--channel", "c"),
                     ("v1.1.0", "--approved", "x", "--approver", "a\nb", "--channel", "c"),
                     ("v1.1.0", "--approved", "x", "--approver", "a", "--channel",
                      "c" * 201)):
            r = run(script, "release-tag", *args, cwd=self.repo.path)
            self.assertEqual(r.returncode, 2, args)
            self.assertIn("error: release-tag: ", r.stderr)

    def test_outside_a_git_repository(self):
        shutil.rmtree(self.repo.path / ".git")
        r = self.repo.tag("v1.1.0", env={"GIT_CEILING_DIRECTORIES": str(self.tmp)})
        self.assertEqual(r.returncode, 1)
        self.assertIn("is not a git repository", r.stderr)

    def test_consumer_mode(self):
        bundle = self.repo.path / ".standards"
        bundle.mkdir()
        shutil.move(self.repo.path / "scripts/standards.py", bundle / "standards.py")
        (bundle / "lock.json").write_text("{}")
        commit_all(self.repo.path, "chore: standards")
        self.repo.release("v1.1.0")
        r = run(bundle / "standards.py", "release-tag", "v1.1.0", "--approved",
                "release/v1.1.0", *OK, cwd=self.tmp)
        self.assertIn("v1.1.0: tag set in this clone", self.passes(r))


RESULTS = {**{c: "passed 3" for c in (
    "secrets", "lint", "tests", "standards", "docs", "risk", "compatibility", "dependencies",
    "platforms", "build")}, "performance": "not-applicable: no performance target"}
TABLE = 'schema = 1\n[repository]\nprofiles = ["cli"]\n[checks]\nrunner = "check.sh"\n'


class ProofOfTheChecksTest(RepoTest):
    """L6: a release of a repository with the table [checks] needs a proof."""

    def setUp(self):
        super().setUp()
        std = self.repo.path / "standards/schemas"
        std.mkdir(parents=True)
        name = "schemas/repository-settings-v1.schema.json"
        for file in ("checks.toml", name):
            shutil.copy2(REPO / "standards" / file, self.repo.path / "standards" / file)
        self.settings()

    def settings(self, text=TABLE):
        self.repo.change("standards.toml", text, "chore: settings")

    def proof(self, ref="HEAD", occasion="release", **changed):
        lines = {**RESULTS, **changed}
        return "\n".join([f"Checks: {occasion} {self.repo.git('rev-parse', ref + '^{tree}')}",
                          *(f"Check: {c} {r}" for c, r in lines.items() if r)]) + "\n"

    def merged(self, proof=None, version="v1.1.0", line="main"):
        """Release a version; its squash message holds the proof."""
        self.repo.release(version, line)
        text = self.proof() if proof is None else proof
        self.repo.git("commit", "-q", "--amend", "-m", f"chore(release): {version} (#7)\n\n{text}")

    def file(self, text):
        path = self.tmp / "proof.txt"
        path.write_bytes(text.encode())
        return str(path)

    def test_l6_1_without_the_table_it_does_not_apply(self):
        self.settings('schema = 1\n[repository]\nprofiles = ["cli"]\n')
        self.repo.release("v1.1.0")
        out = self.passes(self.repo.tag("v1.1.0", "--proof", "missing.txt"))
        self.assertIn("  approver: ok\n  checks: does not apply\n", out)
        self.assertNotIn("Check", self.repo.git("tag", "-l", "--format=%(contents)", "v1.1.0"))

    def test_l6_2_the_message_holds_the_proof(self):
        self.merged()
        proof = self.proof()
        out = self.passes(self.repo.tag("v1.1.0"))
        self.assertIn("  approver: ok\n  checks: ok\n", out)
        message = self.repo.git("tag", "-l", "--format=%(contents)", "v1.1.0")
        self.assertTrue(message.endswith("Approval-channel: PR 7\n" + proof.strip()), message)

    def test_l6_3_a_forgotten_proof_comes_as_a_file(self):
        self.merged("")
        self.fails(self.repo.tag("v1.1.0"), "  checks: FAILED\n", "holds no line 'Checks: '; "
                   "fix: run the entry point on this state and name its output with --proof\n")
        proof = self.proof("release/v1.1.0")
        self.passes(self.repo.tag("v1.1.0", "--proof",
                                  self.file(proof.replace("\n", "\r\n"))))
        message = self.repo.git("cat-file", "tag", "v1.1.0")
        self.assertTrue(message.endswith(proof.strip()), message)

    def test_l6_4_a_proof_that_does_not_fit(self):
        self.merged("")
        for proof, text in (
                (self.proof(occasion="merge"), "the proof is for merge, not for release"),
                (self.proof("v1.0.0"), "the proof belongs to other files"),
                (self.proof(tests=None), "tests: has no result"),
                (self.proof(tests="skipped by Dana: no time"),
                 "tests: belongs to the core and cannot be skipped at release"),
                (self.proof(tests="passed 0: no time"), "tests: passed 0 items")):
            with self.subTest(text):
                self.fails(self.repo.tag("v1.1.0", "--proof", self.file(proof)),
                           f"error: release-tag: {text}")

    def test_l6_4_the_occasion_of_an_older_line(self):
        self.repo.git("branch", "lts/v1")
        self.repo.release("v1.0.1", line="lts/v1")
        r = self.repo.tag("v1.0.1", "--proof", self.file(self.proof()))
        self.fails(r, "the proof is for release, not for release-lts", version="v1.0.1")
        self.passes(self.repo.tag("v1.0.1", "--proof",
                                  self.file(self.proof(occasion="release-lts"))))

    def test_l6_5_the_named_file_counts_alone(self):
        self.merged(self.proof(tests=None))
        self.passes(self.repo.tag("v1.1.0", "--proof", self.file(self.proof()), "--check"))
        self.merged(version="v1.2.0")
        self.fails(self.repo.tag("v1.2.0", "--proof", self.file("nothing")),
                   "holds no line 'Checks: '", version="v1.2.0")

    def test_l6_6_broken_settings_are_the_only_finding(self):
        exception = ('exceptions = [{ rule = "VER-066", reason = "x", approved_by = "Dana", '
                     'expires = "soon" }]\n[checks]')
        for n, (text, error) in enumerate((
                (TABLE + '[checks.release]\ndocs = "sometimes"\n', "checks.release.docs"),
                (TABLE.replace("[checks]", exception), "repository.exceptions[0].expires")), 1):
            self.settings(text)
            self.repo.release(f"v1.{n}.0")
            r = self.repo.tag(f"v1.{n}.0")
            self.fails(r, f"error: release-tag: standards.toml: {error}: ")
            self.assertEqual(r.stdout.count("error: "), 1, r.stdout)

    def test_an_expired_exception_does_not_count(self):
        weak = TABLE + '[checks.release]\ntests = "changed"\n'
        for n, (expires, ok) in enumerate((("2026-01-01", False), ("9999-12-31", True)), 1):
            self.settings(weak.replace("[checks]", (
                'exceptions = [{ rule = "VER-066", reason = "x", approved_by = "Dana", '
                f'expires = "{expires}" }}]\n[checks]'), 1))
            self.repo.release(f"v1.{n}.0")
            r = self.repo.tag(f"v1.{n}.0", "--proof",
                              self.file(self.proof(tests="not-applicable: no program")))
            self.assertEqual(r.returncode, 0 if ok else 1, r.stdout + r.stderr)

    def test_settings_that_are_no_utf8(self):
        with (self.repo.path / "standards.toml").open("ab") as f:
            f.write(b"# \xff\n")
        commit_all(self.repo.path, "chore: settings")
        self.merged()
        self.fails(self.repo.tag("v1.1.0"), "  checks: FAILED\n", "is not UTF-8 text; fix: ")

    def test_other_errors_of_the_settings_do_not_matter(self):
        self.settings(TABLE + "[checksum]\n[writing]\nlanguage = 5\n")
        self.merged()
        self.passes(self.repo.tag("v1.1.0"))


if __name__ == "__main__":
    unittest.main()
