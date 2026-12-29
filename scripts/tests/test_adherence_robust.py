# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Odd input of the command adherence that the review of RM-72 tried."""
import os, subprocess, sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import git
from test_adherence import ON, AdherenceCase, message


class OddInputTest(AdherenceCase):
    def refused(self, repo, code, *args):
        """The error line of a call that must fail without a report."""
        r = self.call(repo, *args)
        text = r.stdout + r.stderr
        self.assertEqual(r.returncode, code, text)
        self.assertNotIn("Traceback", text)
        self.assertNotIn("with records", text)
        return [line for line in text.splitlines() if line.startswith("error: ")][-1]

    def test_refs_that_name_no_commit(self):
        """STH-012: git takes a negated ref, the command does not."""
        repo = self.repo(message(), message())
        for ref in ("^HEAD", "^@", "^HEAD~1", "--all", "HEAD:standards", "a\nb"):
            with self.subTest(ref):
                self.assertIn("names no commit here", self.refused(repo, 1, f"--since={ref}"))

    def test_empty_ref(self):
        repo = self.repo(message())
        self.assertIn("--since needs a value", self.refused(repo, 2, "--since", ""))
        self.assertIn("--since needs a value", self.refused(repo, 2, "--since="))

    def test_settings_that_are_no_file(self):
        """STH-012: a file that cannot be read is an error, not a missing file."""
        repo = self.repo(message())
        path = repo / "standards.toml"
        path.unlink()
        path.symlink_to("nowhere")
        self.assertIn("not a regular file", self.refused(repo, 1))
        path.unlink()
        path.mkdir()
        self.assertIn("not a regular file", self.refused(repo, 1))

    @unittest.skipIf(os.geteuid() == 0, "root can read every file")
    def test_settings_without_access(self):
        repo = self.repo(message())
        (repo / "standards.toml").chmod(0)
        self.assertIn("cannot be read", self.refused(repo, 1))

    def test_signed_commit_and_encoding(self):
        """STH-013: what git prints beside or instead of the message does not count."""
        repo = self.repo(message("Skill: s-learn"))
        head = git(repo, "rev-parse", "HEAD").stdout.strip()
        tree = git(repo, "rev-parse", "HEAD^{tree}").stdout.strip()
        signed = (f"tree {tree}\nparent {head}\nauthor A <a@example.invalid> 1700000000 +0000\n"
                  "committer A <a@example.invalid> 1700000000 +0000\n"
                  "gpgsig -----BEGIN PGP SIGNATURE-----\n \n x\n -----END PGP SIGNATURE-----\n"
                  "\nSkill: ?\n")
        new = subprocess.run(["git", "-C", str(repo), "hash-object", "-t", "commit", "-w",
                              "--stdin"], input=signed, capture_output=True, text=True,
                             check=True).stdout.strip()
        git(repo, "update-ref", "HEAD", new)
        env = {"GIT_CONFIG_COUNT": "2", "GIT_CONFIG_KEY_0": "log.showSignature",
               "GIT_CONFIG_VALUE_0": "true", "GIT_CONFIG_KEY_1": "i18n.logOutputEncoding",
               "GIT_CONFIG_VALUE_1": "UTF-16"}
        report = self.report(repo, env=env)
        self.assertIn(f"1 line is not readable: {new[:12]} line 1", report)
        self.assertRegex(report, r"s-learn +1 +0")


class OddRequestTest(AdherenceCase):
    def test_request_that_is_no_file(self):
        """STH-002: the lint reports what the paragraph in AGENTS.md silently lacks."""
        repo = self.repo(message())
        with (repo / "standards.toml").open("a") as settings:
            settings.write(ON)
        path = repo / "standards/adherence.toml"

        def broken(expected):
            r = self.call(repo, "--check", command="sync")
            self.assertEqual(r.returncode, 1)
            lines = [x for x in r.stdout.splitlines() if "standards/adherence.toml: " in x]
            self.assertEqual(len(lines), 1, r.stdout + r.stderr)
            self.assertIn(expected, lines[0])
            self.assertEqual(lines[0].count("; fix: "), 1)

        path.unlink()
        path.symlink_to("nowhere")
        broken("not a regular file")
        path.unlink()
        path.symlink_to("adherence.toml")
        broken("not a regular file")
        path.unlink()
        outside = self.tmp / "outside.toml"
        outside.write_text('schema = 1\ntext = "Words."\n')
        path.symlink_to(outside)
        broken("outside the repository")
        path.unlink()
        path.write_bytes(b'schema = 1\ntext = "\xff"\n')
        broken("not UTF-8")
        path.unlink()
        path.mkdir()
        broken("not a regular file")


if __name__ == "__main__":
    unittest.main()
