# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Tests of new-project, the templates, and the choice of libraries (feature
specification standards-project-templates@v1). They need no network and no tool of a
language; scripts/check-templates.py runs the checks of the templates themselves."""
import builtins, importlib.util, json, os, re, shutil, subprocess, sys, tempfile, tomllib, unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import REPO, commit_all, copy_repo, git, init_repo, run, standards, tree_hash

PROJECTS = REPO / "templates" / "projects"
CONTRACT = tomllib.loads((REPO / "docs/specs/standards-project-templates/v1/interfaces.toml")
                         .read_text(encoding="utf-8"))
LISTS = {entry["id"]: entry["values"] for entry in CONTRACT["list"]}
LANGUAGES = LISTS["languages"]
GATE = "sh scripts/check.sh"


def load_trial():
    spec = importlib.util.spec_from_file_location("check_templates",
                                                  REPO / "scripts/check-templates.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ProjectCase(unittest.TestCase):
    """One copy of the standards repository for the class, committed, no release."""

    @classmethod
    def setUpClass(cls):
        shared = tempfile.TemporaryDirectory()
        cls.addClassCleanup(shared.cleanup)
        cls.repo = copy_repo(Path(shared.name).resolve() / "standards")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name).resolve()

    def new(self, *args, cwd=None, repo=None):
        return run((repo or self.repo) / "scripts/standards.py", "new-project",
                   *map(str, args), cwd=cwd or self.repo)

    def create(self, target, *args, cwd=None):
        r = self.new(target, *args, "--allow-unreleased", cwd=cwd)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r.stdout

    def refused(self, *args, findings, repo=None):
        """Exit 1 with exactly these findings, given by a part of each line."""
        r = self.new(*args, repo=repo)
        lines = r.stdout.splitlines()
        self.assertEqual((r.returncode, len(lines)), (1, len(findings)), r.stdout + r.stderr)
        for line, part in zip(lines, findings):
            self.assertTrue(line.startswith("error: new-project: "), line)
            self.assertIn(part, line)
            self.assertIn("; fix: ", line)

    def broken_copy(self):
        """A second copy of the repository that a test may change."""
        copy = self.out / "copy"
        shutil.copytree(self.repo, copy, symlinks=True)
        return copy


class NewProjectTest(ProjectCase):
    """P1: a new project."""

    def test_a_project_from_a_release(self):
        copy = self.broken_copy()
        git(copy, "tag", "-a", "v9.9.9", "-m", "v9.9.9")
        r = self.new(self.out / "billing-api", "--language", "python", repo=copy)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        lines = r.stdout.splitlines()
        created = [l.removeprefix("created: ") for l in lines if l.startswith("created: ")]
        self.assertEqual(created, sorted(created))
        self.assertIn("src/billing_api/cli.py", created)
        self.assertNotIn("template.toml", created)
        self.assertRegex(r.stdout, r"installed \S.* v9\.9\.9 \([0-9a-f]{12}\) into "
                                   rf"{re.escape(str(self.out))}/billing-api/\.standards\n")
        self.assertEqual(lines[lines.index("next steps:"):], [
            "next steps:", f"  1. cd {self.out}/billing-api",
            "  2. git init, unless the folder is a clone", "  3. uv sync --locked",
            f"  4. {GATE}",
            "  5. choose a licence, then replace the example; README.md says where"])

    def test_every_template_loses_its_name(self):
        for language in LANGUAGES:
            with self.subTest(language=language):
                target = self.out / language
                out = self.create(target, "--language", language, "--name", "billing-api")
                created = re.findall(r"^created: (.*)$", out, re.M)
                tracked = git(self.repo, "ls-files", f"templates/projects/{language}").stdout
                self.assertEqual(len(created), len(tracked.splitlines()) - 1)
                for path in created:
                    text = (target / path).read_text(encoding="utf-8")
                    self.assertNotIn("starter", (path + text).lower(), path)
                    source = PROJECTS / language / path.replace(
                        "billing_api", "starter_app").replace("billing-api", "starter-app")
                    self.assertEqual(os.access(target / path, os.X_OK),
                                     os.access(source, os.X_OK), path)
                self.assertFalse((target / "template.toml").exists())
                check = run(target / ".standards/standards.py", "check", cwd=target)
                self.assertEqual(check.returncode, 0, check.stdout + check.stderr)

    def test_untracked_files_stay_out_and_the_name_is_replaced_once(self):
        copy = self.broken_copy()
        (copy / "templates/projects/python/.env").write_text("STARTER_APP_FILE=mine\n")
        r = self.new(self.out / "p", "--language", "python", "--name", "my-starter-app",
                     "--allow-unreleased", repo=copy)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse((self.out / "p/.env").exists())
        settings = tomllib.loads((self.out / "p/pyproject.toml").read_text())
        self.assertEqual(settings["project"]["name"], "my-starter-app")
        self.assertTrue((self.out / "p/src/my_starter_app").is_dir())

    def test_a_clone_with_a_licence_and_a_space_in_the_path(self):
        target = self.out / "my work" / "billing"
        init_repo(target)
        (target / "LICENSE").write_text("mine\n")
        before = {p: t for p, t in tree_hash(target).items()}
        head = (target / ".git/HEAD").read_text()
        self.create(".", "--language", "go", cwd=target)
        self.assertEqual(before["LICENSE"], tree_hash(target)["LICENSE"])
        self.assertEqual((target / ".git/HEAD").read_text(), head)
        self.assertIn("module example.com/billing\n", (target / "go.mod").read_text())
        out = self.create(self.out / "my work" / "other", "--language", "c")
        self.assertIn(f"  1. cd '{self.out}/my work/other'\n", out)
        self.assertIn(f"  3. {GATE}\n", out)   # no setup, so no step for it

    def test_a_module_path(self):
        self.create(self.out / "billing", "--language", "go",
                    "--module", "example.org/team/billing")
        self.assertIn("module example.org/team/billing\n",
                      (self.out / "billing/go.mod").read_text())
        code = "".join(p.read_text() for p in (self.out / "billing").rglob("*.go"))
        self.assertIn('"example.org/team/billing/', code)
        self.assertNotIn("example.com/", code)

    def test_the_fingerprint_of_zig(self):
        self.create(self.out / "billing", "--language", "zig")
        self.assertIn(".fingerprint = 0xec224caa0c95c7ec",
                      (self.out / "billing/build.zig.zon").read_text())
        for digest in (b"\0" * 32, b"\xff" * 32):   # the compiler refuses these halves
            with mock.patch.object(standards.hashlib, "sha256") as sha256:
                sha256.return_value.digest.return_value = digest
                self.assertEqual(standards.zig_fingerprint("billing"), 0xec224caa00000001)

    def test_an_executable_file_stays_one(self):
        copy = self.broken_copy()
        (copy / "templates/projects/c/scripts/check.sh").chmod(0o755)
        commit_all(copy, "make the gate executable")
        r = self.new(self.out / "p", "--language", "c", "--name", "billing",
                     "--allow-unreleased", repo=copy)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(os.access(self.out / "p/scripts/check.sh", os.X_OK))
        self.assertFalse(os.access(self.out / "p/README.md", os.X_OK))

    def test_the_folder_as_a_word_of_the_shell(self):
        for text, word in (("a b", "'a b'"), ("-", "./-"), ("it's", "'it'\"'\"'s'"),
                           ("a\nb\x1b'", "$'a\\012b\\033\\047'")):
            with self.subTest(text=text):
                self.assertEqual(standards.shell_word(text), word)
        target = self.out / "one\ntwo"
        out = self.create(target, "--language", "c", "--name", "billing")
        self.assertNotIn("\ntwo", out)

    def test_the_same_arguments_give_the_same_files(self):
        for folder in ("one", "two"):
            self.create(self.out / folder, "--language", "rust", "--name", "billing")
        self.assertEqual(tree_hash(self.out / "one"), tree_hash(self.out / "two"))


class RefusalTest(ProjectCase):
    """P2: refusals; nothing is written."""

    def test_folders(self):
        (self.out / "full").mkdir()
        (self.out / "full/notes.txt").write_text("mine\n")
        (self.out / "file").write_text("mine\n")
        (self.out / "empty").mkdir()
        (self.out / "link").symlink_to("empty")
        before = tree_hash(self.out)
        for folder, cause in (("full", "is not empty"), ("link", "is a symlink"),
                              ("file", "is not a folder"),
                              ("missing/billing", "has no parent folder")):
            with self.subTest(folder=folder):
                self.refused(self.out / folder, "--language", "python", "--name", "billing",
                             "--allow-unreleased", findings=[cause])
        for folder in (self.repo / "billing", self.repo.parent):
            with self.subTest(folder=folder):
                self.refused(folder, "--language", "python", "--name", "billing",
                             "--allow-unreleased",
                             findings=["is inside or contains the standards repository"])
        self.assertEqual(tree_hash(self.out), before)
        self.assertFalse((self.repo / "billing").exists())
        (self.out / "way").symlink_to(self.repo)   # leads into the repository
        self.refused(self.out / "way/billing", "--language", "python",
                     "--allow-unreleased",
                     findings=["is inside or contains the standards repository"])
        self.refused(self.out / ("a" * 300), "--language", "python", "--name", "billing",
                     "--allow-unreleased", findings=["cannot be written (File name too long)"])

    def test_names(self):
        form, word = "does not match", "is a reserved word of"
        for language, name, cause in (
                ("python", "Billing", form), ("python", "a", form), ("python", "x--y", form),
                ("python", "a" * 31, form), ("python", "import", word),
                ("python", "pytest", word), ("rust", "serde", word)):
            with self.subTest(name=name):
                self.refused(self.out / "p", "--language", language, "--name", name,
                             "--allow-unreleased", findings=[cause])
        for module in ("..", "fmt", "-x.org/a", "a.org/../b", "a.org/b.", "a.org/con",
                       "a.org/" + "b" * 200):
            with self.subTest(module=module):
                self.refused(self.out / "p", "--language", "go", f"--module={module}",
                             "--name", "billing", "--allow-unreleased",
                             findings=["is not a module path"])
        self.assertEqual(list(self.out.iterdir()), [])
        self.assertTrue(standards.module_ok("a.org/" + "b" * 194))
        self.assertFalse(standards.module_ok("a.org/" + "b" * 195))
        self.assertIsNotNone(standards.name_problem("a-b", "c", ["a_b"]))
        self.assertIsNotNone(standards.name_problem("a-b", "c", ["a-b"]))
        self.assertIsNone(standards.name_problem("a-b", "c", ["ab"]))

    def test_all_findings_in_one_run_and_the_release(self):
        (self.out / "full").mkdir()
        (self.out / "full/notes.txt").write_text("mine\n")
        copy = self.broken_copy()
        (copy / "README.md").write_text("changed\n")
        self.refused(self.out / "full", "--language", "python", "--name", "import",
                     repo=copy, findings=["is not empty", "is a reserved word of python",
                                          "is not a clean checkout"])
        self.refused(self.out / "p", "--language", "python", "--name", "billing",
                     findings=["HEAD is no release"])

    def test_languages_and_templates(self):
        self.refused(self.out / "p", "--language", "cobol", "--allow-unreleased",
                     "--name", "billing",
                     findings=[f"use one of {', '.join(sorted(LANGUAGES))}"])
        copy = self.broken_copy()
        manifest = copy / "templates/projects/python/template.toml"
        manifest.write_text(manifest.read_text().replace("gate = ", "gates = "))
        (copy / "templates/projects/go/link").symlink_to("go.mod")
        commit_all(copy, "break two templates")
        self.refused(self.out / "p", "--language", "python", "--name", "billing",
                     "--allow-unreleased", repo=copy,
                     findings=["templates/projects/python: template.toml is not valid: "])
        self.refused(self.out / "p", "--language", "go", "--name", "billing",
                     "--allow-unreleased", repo=copy, findings=["is a symlink"])
        self.refused(self.out / "p", "--language", "go", "--name", "go",
                     "--allow-unreleased", repo=copy,
                     findings=["is a symlink", "is a reserved word of go"])
        (copy / ".git/HEAD").write_text("nothing\n")
        self.refused(self.out / "p", "--language", "go", "--name", "billing",
                     "--allow-unreleased", repo=copy,
                     findings=["git cannot read the standards repository"])

    def test_a_bundle_without_templates(self):
        r = run(self.repo / "scripts/standards.py", "new-bundle", self.out / "bundle",
                "--name", "example", "--owner", "example", cwd=self.repo)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse((self.out / "bundle/templates/projects").exists())
        if not (self.out / "bundle/.git").exists():
            init_repo(self.out / "bundle")
        commit_all(self.out / "bundle", "start")
        self.refused(self.out / "p", "--language", "python", "--allow-unreleased",
                     repo=self.out / "bundle", findings=["has no project templates"])

    def test_usage_errors(self):
        python = ("--language", "python")
        for args in ((), python, ("p",), ("p", "q", *python),
                     ("p", *python, "--name", "aa", "--name", "bb"),
                     ("p", *python, "--module", "a.org/b"), ("p", *python, "--force")):
            with self.subTest(args=args):
                r = self.new(*args, cwd=self.repo)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.create(self.out / "billing", *python)
        r = run(self.out / "billing/.standards/standards.py", "new-project", "p", *python,
                cwd=self.out / "billing")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)


class RollbackTest(unittest.TestCase):
    """P2.4: a write that fails leaves nothing of the command."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.target = Path(tmp.name).resolve() / "billing"
        init_repo(self.target)
        (self.target / "LICENSE").write_text("mine\n")

    def create(self, install):
        """The lines of a run whose installation is `install`."""
        said = []
        with mock.patch.object(builtins, "print", lambda *a, **_: said.append(str(a[0]))), \
                self.assertRaises(SystemExit) as stopped:
            standards.create_project(REPO, [str(self.target), "--language", "python"],
                                     lambda allowed: None, install)
        self.assertEqual(stopped.exception.code, 1)
        return "\n".join(said)

    def left(self):
        return sorted(p.name for p in self.target.iterdir())

    def test_a_new_folder_disappears_again(self):
        self.target = self.target.parent / "new"

        def install(folder, _):
            (folder / ".standards/sub").mkdir(parents=True)
            (folder / ".standards/sub/file").write_text("x")
            (folder / ".claude").mkdir()
            (folder / ".claude/link").symlink_to(self.target.parent / "billing")
            raise OSError("no space left")

        self.assertIn("nothing was kept", self.create(install))
        self.assertFalse(self.target.exists())
        self.assertTrue((self.target.parent / "billing/LICENSE").is_file())

    def test_a_file_of_somebody_else_stays(self):
        self.target = self.target.parent / "new"

        def install(folder, _):
            (folder / "notes.txt").write_text("mine\n")
            (folder / "src/notes.txt").write_text("mine\n")
            raise OSError("no space left")

        said = self.create(install)
        self.assertIn(f"could not be removed: {self.target / 'src'}", said)
        self.assertEqual(self.left(), ["notes.txt", "src"])
        self.assertEqual([p.name for p in (self.target / "src").iterdir()], ["notes.txt"])

    def test_nothing_is_written_over_or_through_a_link(self):
        """Another run of the command was faster and owns the folder."""
        other = self.target.parent / "other"
        other.write_text("mine\n")
        real = standards.plan_project

        def plan(*args):
            planned = real(*args)
            (self.target / ".env.example").symlink_to(other)
            (self.target / "README.md").write_text("mine\n")
            return planned

        with mock.patch.object(standards, "plan_project", plan):
            self.create(lambda *_: self.fail("the installation must not start"))
        self.assertEqual(self.left(), [".env.example", ".git", "LICENSE", "README.md"])
        self.assertEqual(other.read_text(), "mine\n")

    def test_an_unexpected_error_also_removes_the_project(self):
        def install(*_):
            raise UnicodeDecodeError("utf-8", b"x", 0, 1, "broken")

        with self.assertRaises(UnicodeDecodeError):
            standards.create_project(REPO, [str(self.target), "--language", "python"],
                                     lambda allowed: None, install)
        self.assertEqual(self.left(), [".git", "LICENSE"])

    def test_the_fourth_file_cannot_be_written(self):
        real, count = builtins.open, []

        def failing(file, mode="r", *args, **kwargs):
            if mode == "xb":
                count.append(file)
                if len(count) == 4:
                    raise OSError("no space left")
            return real(file, mode, *args, **kwargs)

        with mock.patch.object(builtins, "open", failing):
            said = self.create(lambda *_: self.fail("the installation must not start"))
        self.assertEqual(len(count), 4)
        self.assertIn("cannot be written (no space left)", said)
        self.assertIn("nothing was kept", said)
        self.assertEqual(self.left(), [".git", "LICENSE"])

    def test_the_installation_fails(self):
        def install(folder, _):
            (folder / ".standards").mkdir()
            (folder / ".standards/lock.json").write_text("{}")
            raise SystemExit("error: disk is gone")

        said = self.create(install)
        self.assertIn("cannot be written (disk is gone)", said)
        self.assertEqual(self.left(), [".git", "LICENSE"])

    def test_what_cannot_be_removed_is_named(self):
        def install(*_):
            raise OSError("no space left")

        real = Path.unlink

        def unlink(path, *args, **kwargs):
            if path.name == "README.md":
                raise PermissionError("not allowed")
            return real(path, *args, **kwargs)

        with mock.patch.object(Path, "unlink", unlink):
            said = self.create(install)
        self.assertIn(f"could not be removed: {self.target / 'README.md'}", said)
        self.assertEqual(self.left(), [".git", "LICENSE", "README.md"])


def lock_packages(folder):
    """The names of all packages in the lockfile of a template."""
    if (folder / "uv.lock").exists():
        lock = tomllib.loads((folder / "uv.lock").read_text(encoding="utf-8"))
        return {p["name"] for p in lock["package"]}
    if (folder / "Cargo.lock").exists():
        lock = tomllib.loads((folder / "Cargo.lock").read_text(encoding="utf-8"))
        return {p["name"] for p in lock["package"]}
    if (folder / "pnpm-lock.yaml").exists():
        text = (folder / "pnpm-lock.yaml").read_text(encoding="utf-8")
        parts = text.split("\npackages:\n")[1:]   # one of pnpm itself, one of the project
        packages = "\n".join(p.split("\nsnapshots:\n")[0] for p in parts)
        return set(re.findall(r"^  '?(@?[^@'\s]+)@", packages, re.M))
    return set()


class TemplateTest(unittest.TestCase):
    """SPT-009, SPT-012, SPT-016, SPT-020: what every template holds."""

    def test_template_guide_and_schema_exist_for_each_language(self):
        self.assertEqual(sorted(p.parent.name for p in PROJECTS.glob("*/template.toml")),
                         sorted(LANGUAGES))
        schema = json.loads((REPO / "standards/schemas/repository-settings-v1.schema.json")
                            .read_text())
        allowed = schema["properties"]["repository"]["properties"]["languages"]["items"]["enum"]
        for language in LANGUAGES:
            self.assertIn(language, allowed)
            self.assertTrue((REPO / f"standards/languages/{language}.md").is_file(), language)
        libraries = schema["properties"]["libraries"]["properties"]
        self.assertEqual(sorted(libraries), sorted(LISTS["library_languages"]))
        self.assertEqual(sorted(schema["$defs"]["libraries"]["properties"]),
                         sorted(LISTS["topics"]))

    def test_the_topics_of_the_guides(self):
        for language in LISTS["table_languages"]:
            text = (REPO / f"standards/languages/{language}.md").read_text(encoding="utf-8")
            table = text.split("\n## Libraries\n")[1].split("\n## ")[0]
            topics = re.findall(r"^\| `([a-z-]+)` \| [^|–]+ \| [^|]+ \|$", table, re.M)
            self.assertGreater(len(topics), 5, language)
            self.assertEqual(len(topics), len(set(topics)), language)
            self.assertLessEqual(set(topics), set(LISTS["topics"]), language)
            self.assertIn("| Avoid |", table)

    def test_manifests(self):
        for language in LANGUAGES:
            folder = PROJECTS / language
            manifest = standards.template_manifest(
                (folder / "template.toml").read_text(encoding="utf-8"), language)
            self.assertEqual(manifest["gate"], GATE.split(), language)
            missing = {re.sub(r"^@", "", p) for p in lock_packages(folder)
                       if "/" not in p} - {"starter-app"} - set(manifest["reserved"])
            self.assertEqual(missing, set(), language)
            for name in LISTS["trial_names"]:
                self.assertIsNone(standards.name_problem(name, language, manifest["reserved"]))

    def test_a_wrong_manifest_is_refused(self):
        text = (PROJECTS / "c/template.toml").read_text(encoding="utf-8")
        for old, new, key in (("schema = 1", "schema = 2", "schema"),
                              ('language = "c"', 'language = "d"', "language"),
                              ("schema = 1", "schema = true", "schema"),
                              ("needs = [", "need = [", "need"),
                              ("setup = []", "setup = [[]]", "setup"),
                              ("reports = ", "says = ", "fault")):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, f"not valid: .*{key}"):
                standards.template_manifest(text.replace(old, new, 1), "c")
        with self.assertRaisesRegex(ValueError, "no TOML"):
            standards.template_manifest("[", "c")

    def test_required_files(self):
        for language in LANGUAGES:
            with self.subTest(language=language):
                folder = PROJECTS / language
                self.assertIn("## Replace the example", (folder / "README.md").read_text())
                self.assertTrue((folder / "AGENTS.md").is_file())
                self.assertEqual((folder / "CLAUDE.md").read_text(), "@AGENTS.md\n")
                settings = tomllib.loads((folder / "standards.toml").read_text())["repository"]
                self.assertEqual(settings["languages"], [language])
                self.assertEqual(settings["profiles"],
                                 ["documentation" if language == "web" else "cli"])
                self.assertEqual((folder / ".env.example").is_file(), language != "web")
                ignored = git(REPO, "check-ignore", "--no-index", "-q",
                              f"templates/projects/{language}/.env", check=False)
                self.assertEqual(ignored.returncode, 0, ".env is not ignored")
                self.assertFalse((folder / "LICENSE").exists())
                gate = (folder / "scripts/check.sh").read_text()
                self.assertIn('cd "$(dirname "$0")/.."', gate)
                self.assertIn(":!.standards", gate)
        self.assertIn("BSD Zero Clause License", (PROJECTS / "LICENSE").read_text())

    def test_the_words_of_the_template_disappear(self):
        for language in LANGUAGES:
            for path, (text, _) in standards.template_files(REPO, language)[0].items():
                if path != "template.toml":
                    new = standards.renamed(path + "\n" + text, "billing-api",
                                            "example.com/billing-api")
                    self.assertNotIn("starter", new.lower(), f"{language}/{path}")


class EntryPointTest(ProjectCase):
    """scripts/check of the templates (VER-067). check.sh is replaced, so that no tool of
    the language is needed; its real numbers are seen when the templates are tried."""

    STUB = "#!/bin/sh\necho \"the $1\"\necho 'checked: 3'\n"

    def setUp(self):
        super().setUp()
        self.project = self.out / "billing-api"
        self.create(self.project, "--language", "python")
        init_repo(self.project)
        self.commit("scripts/check.sh", self.STUB)

    def commit(self, path, text):
        (self.project / path).write_text(text, encoding="utf-8")
        commit_all(self.project)

    def check(self, *args):
        return subprocess.run(["scripts/check", *args], cwd=self.project, text=True,
                              capture_output=True, stdin=subprocess.DEVNULL)

    def fails(self, *args, says):
        r = self.check(*args)
        self.assertEqual((r.returncode, r.stdout), (1, ""), r.stderr)
        self.assertIn(says, r.stderr)

    def test_a_proof_for_a_merge(self):
        r = self.check("merge")
        self.assertEqual(r.returncode, 0, r.stderr)
        tree = git(self.project, "rev-parse", "HEAD^{tree}").stdout.strip()
        self.assertRegex(r.stdout, f"^Checks: merge {tree}\nCheck: secrets passed [1-9][0-9]*\n"
                                   "Check: lint passed 3\nCheck: tests passed 3\n$")
        r = self.check("push")
        self.assertEqual((r.returncode, r.stdout), (0, ""), r.stderr)
        self.assertNotIn("the lint", r.stderr)

    def test_a_check_that_a_person_skips(self):
        r = self.check("merge", "--skip", "lint", "Dana", "a \\n in it")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("\nCheck: lint skipped by Dana: a \\n in it\n", r.stdout)
        self.fails("merge", "--skip", "secrets", "Dana", "x", says="cannot be skipped")
        self.fails("merge", "--skip", "docs", "Dana", "x", says="not due")
        self.fails("merge", "--skip", "lint", says="expected [--base <ref>]")

    def test_the_target_branch_counts(self):
        """STP-018, STP-019: a branch cannot switch off a check for itself."""
        r = self.check("merge")
        self.assertIn("origin has no branch or no earlier commit for merge yet", r.stderr)
        self.assertIn("compared with: nothing", r.stderr)
        git(self.project, "update-ref", "refs/remotes/origin/main", "HEAD")
        git(self.project, "switch", "-q", "-c", "work")
        settings = (self.project / "standards.toml").read_text()
        self.commit("standards.toml", settings + '\n[checks.merge]\nlint = "never"\n')
        r = self.check("merge")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Check: lint passed 3\n", r.stdout)
        self.assertIn("weaker here: lint: never, but always in refs/remotes/origin/main", r.stderr)
        git(self.project, "tag", "origin/main")   # a tag of this name does not count
        self.assertIn("Check: lint passed 3\n", self.check("merge").stdout)
        self.assertNotIn("Check: lint", self.check("merge", "--base", "HEAD").stdout)
        git(self.project, "update-ref", "refs/remotes/origin/main", "HEAD")   # merged
        self.assertIn("compared with: HEAD^ (", self.check("merge").stderr)
        self.commit("README.md", "next\n")
        self.assertNotIn("Check: lint", self.check("merge").stdout)
        self.fails("merge", "--base", "nowhere", says="nowhere names no commit")
        for name, commit in (("v1", "HEAD~2"), ("v2", "HEAD~1")):
            git(self.project, "update-ref", f"refs/remotes/origin/lts/{name}", commit)
        self.assertIn("compared with: refs/remotes/origin/lts/v2 (", self.check("merge-lts").stderr)
        # As near as v2, but with a commit of its own.
        own = git(self.project, "commit-tree", "HEAD~1^{tree}", "-p", "HEAD~1", "-m", "x").stdout.strip()
        git(self.project, "update-ref", "refs/remotes/origin/lts/a", own)
        self.assertIn("with: refs/remotes/origin/lts/v2 (", self.check("merge-lts").stderr)

    def test_no_proof(self):
        self.fails("release", says="dependencies is due, and scripts/check does not know")
        self.assertNotEqual(self.check("deploy").returncode, 0)
        self.commit("scripts/check.sh", "#!/bin/sh\necho 'checked: 0'\n")
        self.fails("merge", says="nothing was checked")
        self.commit("scripts/check.sh", "#!/bin/sh\necho broken\nexit 1\n")
        self.fails("merge", says="broken")
        self.commit("scripts/check.sh", self.STUB + "touch left-over\n")
        self.fails("merge", says="changed while the checks ran")
        self.fails("merge", says="commit first")

    def test_a_credential_in_a_file_and_in_the_history(self):
        self.commit("key.txt", "ghp_" + "a" * 36 + "\n")
        self.fails("push", says="key.txt:1:")
        self.commit("key.txt", "gone\n")
        self.fails("push", says="a commit added")

    def test_the_same_in_every_template(self):
        same = (PROJECTS / "python/scripts/check").read_bytes()
        for language in LANGUAGES:
            with self.subTest(language=language):
                folder = PROJECTS / language
                self.assertEqual((folder / "scripts/check").read_bytes(), same)
                self.assertTrue(os.access(folder / "scripts/check", os.X_OK))
                self.assertTrue(os.access(folder / ".githooks/pre-push", os.X_OK))
                settings = tomllib.loads((folder / "standards.toml").read_text())
                self.assertEqual(settings["checks"], {"runner": "scripts/check", "preset": "light"})
                self.assertEqual((folder / "scripts/check.sh").read_text().count("checked: $("), 2)


class LibraryChoiceTest(ProjectCase):
    """P4: the choice of libraries in standards.toml."""

    def check(self, text):
        repo = self.out / "billing"
        if not repo.exists():
            self.create(repo, "--language", "python")
            self.settings = (repo / "standards.toml").read_text()
        (repo / "standards.toml").write_text(self.settings + text)
        return run(repo / ".standards/standards.py", "check", cwd=repo)

    def test_choices(self):
        without = self.check("")
        self.assertEqual(without.returncode, 0, without.stdout)
        skills = tree_hash(self.out / "billing/.agents")
        block = (self.out / "billing/AGENTS.md").read_bytes()
        r = self.check('\n[libraries.python]\ndates = "whenever"\n[libraries.go]\n'
                       'command-line = "github.com/spf13/cobra"\n')
        self.assertEqual((r.returncode, r.stdout), (0, without.stdout))
        r = run(self.out / "billing/.standards/standards.py", "sync", cwd=self.out / "billing")
        self.assertEqual((r.returncode, tree_hash(self.out / "billing/.agents"),
                          (self.out / "billing/AGENTS.md").read_bytes()), (0, skills, block))
        for text, key in (('[libraries.python]\ndate = "whenever"', "date"),
                          ('[libraries.cobol]\ndates = "x"', "cobol"),
                          ('[libraries.web]\nui = "x"', "web"),
                          ('[libraries.python]\ndates = ""', "dates"),
                          ('[libraries.python]\ndates = "  "', "dates"),
                          ('[libraries.python]\ndates = "a\\nb"', "dates")):
            with self.subTest(text=text):
                r = self.check(f"\n{text}\n")
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn(key, r.stdout)
                self.assertIn("standards.toml", r.stdout)


class TrialTest(ProjectCase):
    """P3.2: the trial script, with programs that only pretend to be there."""

    def trial(self, *languages, gate_finds=True, missing=(), fails=None, says=None):
        """(exit status, lines) of a trial with simulated steps. `fails` is a word of the
        command that fails, `says` what the gate prints about the fault."""
        trial = load_trial()
        self.steps = []

        def pretend(command, folder):
            self.steps.append(command)
            if command[:2] == ["git", "status"]:
                return True, ""
            if fails and any(fails in word for word in command):
                return False, "it broke\n"
            if "new-project" in command:
                Path(command[3]).mkdir()
            planted = list(Path(folder).rglob("*fault*")) or "zig" in str(folder)
            if command == GATE.split() and planted and "billing-api" in str(folder):
                self.gates = getattr(self, "gates", 0) + 1
                manifest = tomllib.loads((PROJECTS / self.language(folder) / "template.toml")
                                         .read_text())
                return not gate_finds, says or manifest["fault"]["reports"]
            return True, ""

        said = []
        with mock.patch.object(trial, "run", pretend), \
                mock.patch.object(trial.shutil, "which",
                                  lambda p: None if p in missing else p), \
                mock.patch.object(trial.tempfile, "mkdtemp", lambda prefix: self.workplace()), \
                mock.patch.object(builtins, "print", lambda *a, **_: said.append(str(a[0]))):
            code = trial.main(list(languages))
        return code, said

    def workplace(self):
        (self.out / "trial").mkdir(exist_ok=True)
        return str(self.out / "trial")

    @staticmethod
    def language(folder):
        return Path(folder).name.split("-")[0]

    def test_a_missing_program(self):
        code, said = self.trial("python", "rust", missing={"cargo"})
        self.assertEqual((code, said), (1, [
            "python: ok (3 names, planted fault found)", "rust: not checked, needs cargo",
            "templates: 1 of 2 passed"]))
        names = [c[c.index("--name") + 1] for c in self.steps if "--name" in c]
        self.assertEqual(names, LISTS["trial_names"])
        steps = [c for c in self.steps if "new-project" not in c and c[:2] != ["git", "status"]]
        check = [sys.executable, ".standards/standards.py", "check"]
        once = [["git", "init", "--quiet"], ["uv", "sync", "--locked"], GATE.split(), check]
        self.assertEqual(steps, [*once, *once, GATE.split(), *once])
        self.assertEqual(list((self.out / "trial").iterdir()) if (self.out / "trial").exists()
                         else [], [])

    def test_each_step_can_fail(self):
        for word, step in (("new-project", "new-project"), ("init", "git init"),
                           ("download", "setup"), ("check.sh", "gate"),
                           (".standards/", "standards check")):
            with self.subTest(step=step):
                shutil.rmtree(self.out / "trial", ignore_errors=True)
                code, said = self.trial("go", fails=word)
                self.assertEqual(code, 1)
                self.assertEqual(said[0], "it broke\n")
                self.assertRegex(said[1], f"^go: failed at {step} with the name ab; fix: ")
                self.assertEqual(said[2], "templates: 0 of 1 passed")
        shutil.rmtree(self.out / "trial", ignore_errors=True)
        code, said = self.trial("go", says="something else")
        self.assertEqual(code, 1)
        self.assertIn("failed at planted fault", "".join(said))

    def test_removing_a_project_follows_no_link(self):
        folder, outside = self.out / "project", self.out / "outside"
        (folder / "locked").mkdir(parents=True)
        outside.mkdir(mode=0o700)
        (folder / "locked/link").symlink_to(outside)
        (folder / "locked/dangling").symlink_to(self.out / "nothing")
        (folder / "locked").chmod(0o500)
        load_trial().remove(folder)
        self.assertFalse(folder.exists())
        self.assertEqual(outside.stat().st_mode & 0o777, 0o700)

    def test_a_fault_that_stays_hidden(self):
        code, said = self.trial("go", gate_finds=False)
        self.assertEqual(code, 1)
        self.assertRegex("\n".join(said), "go: failed at planted fault with the name "
                                          "billing-api; fix: read the output above; kept: ")

    def test_unknown_language_and_unclean_checkout(self):
        r = run(self.repo / "scripts/check-templates.py", "cobol", cwd=self.out)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        copy = self.broken_copy()
        (copy / "README.md").write_text("changed\n")
        r = run(copy / "scripts/check-templates.py", "python", cwd=self.out)
        self.assertEqual((r.returncode, r.stdout.count("\n")), (1, 1), r.stderr)
        self.assertIn("not a clean checkout", r.stdout)


if __name__ == "__main__":
    unittest.main()
