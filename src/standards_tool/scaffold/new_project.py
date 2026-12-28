# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The files of a new project: a template of one language with another name."""
import hashlib, os, re, shlex, sys, zlib
from pathlib import Path

from ..formats import load_toml
from ..foundation import (
    TEMPLATES, VENDOR_DIR, finding_exit, git, git_exact, parse_options, plain, printed,
    shown, usage_error,
)

PROJECTS = f"{TEMPLATES}/projects"
TEMPLATE_MANIFEST = "template.toml"
PROJECT_NAME = re.compile(r"[a-z][a-z0-9]*(-[a-z0-9]+)*")   # fullmatch
PROJECT_NAME_FORM = "[a-z][a-z0-9]*(-[a-z0-9]+)*"
NAME_MIN, NAME_MAX, MODULE_MAX = 2, 30, 200
MODULE_LABEL = r"[a-z0-9]([a-z0-9-]*[a-z0-9])?"
MODULE_PATH = re.compile(   # fullmatch
    rf"{MODULE_LABEL}(\.{MODULE_LABEL})+(/[A-Za-z0-9_]([A-Za-z0-9._-]*[A-Za-z0-9_-])?)*")
MODULE_REFUSED = re.compile(r"(con|prn|aux|nul|com[1-9]|lpt[1-9])(\..*)?", re.I)   # by Go
KEPT = {".git", "LICENSE"}   # what an existing folder may hold
REPLACED = re.compile(r"example\.com/starter-app|starter-app|starter_app|STARTER_APP")
FINGERPRINT = re.compile(r"(\.fingerprint = )0x[0-9a-f]+")
PROJECT_FAILURES = (OSError, SystemExit, KeyboardInterrupt)
INSTALLED = (VENDOR_DIR, ".agents", ".claude")   # what the installation adds


class ProjectOptions:
    """The arguments of new-project; a usage error ends the command."""

    def __init__(self, rest):
        opts, operands = parse_options("new-project", rest,
                                       {"--language", "--name", "--module"},
                                       {"--allow-unreleased"})
        if not operands or not operands[0]:
            usage_error("new-project: <dir> is required")
        if len(operands) > 1:
            usage_error(f"new-project: unexpected operand {shown(operands[1])}")
        if "--language" not in opts:
            usage_error("new-project: --language is required")
        self.shown_dir, self.language = operands[0], opts["--language"]
        if "--module" in opts and self.language != "go":
            usage_error("new-project: --module is only for the language go")
        self.dir = Path(os.path.abspath(operands[0]))
        self.name = opts.get("--name", self.dir.name)
        self.module = opts.get("--module")
        self.allow_unreleased = "--allow-unreleased" in opts


def template_languages(root):
    """The languages with a tracked manifest, sorted; None if git cannot read HEAD."""
    found = git(root, "ls-tree", "-r", "-z", "--name-only", "HEAD", "--",
                f"{PROJECTS}/", strip=False)
    if found is None:
        return None
    parts = [p.split("/") for p in found.split("\0")]
    return sorted(p[2] for p in parts if len(p) == 4 and p[3] == TEMPLATE_MANIFEST)


def template_files(root, language):
    """({path in the template: (text, executable)} as git holds them at HEAD, what is
    wrong with the first path that is no file, or None). The text can hold undecodable
    bytes."""
    prefix, files, problem = f"{PROJECTS}/{language}/", {}, None
    listed = git(root, "ls-tree", "-r", "-z", "HEAD", "--", prefix, strip=False) or ""
    for entry in filter(None, listed.split("\0")):
        head, path = entry.split("\t", 1)
        mode, _, blob = head.split()
        if mode not in ("100644", "100755"):
            problem = problem or f"{shown(path)} is a symlink"
            continue
        text, _ = git_exact(root, "cat-file", "blob", blob)
        if text is None:
            problem = problem or f"{shown(path)} is missing in git"
            continue
        files[path[len(prefix):]] = text, mode == "100755"
    return files, problem


def is_words(value):
    """True for a list of texts that are not empty."""
    return isinstance(value, list) and all(isinstance(v, str) and v for v in value)


def template_manifest(text, language):
    """The manifest of a template; ValueError names the first key that is wrong."""
    try:
        data = load_toml(text)
    except ValueError:
        raise ValueError(f"{TEMPLATE_MANIFEST} is not valid: no TOML") from None
    fault = data.get("fault")
    right = {
        "schema": type(data.get("schema")) is int and data["schema"] == 1,
        "language": data.get("language") == language,
        "needs": is_words(data.get("needs")),
        "setup": isinstance(data.get("setup"), list)
        and all(c and is_words(c) for c in data["setup"]),
        "gate": bool(data.get("gate")) and is_words(data["gate"]),
        "reserved": is_words(data.get("reserved")),
        "fault": isinstance(fault, dict) and set(fault) == {"file", "content", "reports"}
        and is_words(list(fault.values())),
    }
    wrong = [k for k in data if k not in right] + [k for k, ok in right.items() if not ok]
    if wrong:
        raise ValueError(f"{TEMPLATE_MANIFEST} is not valid: {shown(wrong[0])}")
    return data


def folder_problem(root, target):
    """Why the folder cannot become a project, or None. OSError if it cannot be read."""
    if target.is_symlink():
        return "is a symlink"
    if not target.parent.is_dir():
        return "has no parent folder"
    real, here = target.parent.resolve() / target.name, root.resolve()
    if real == here or here in real.parents or real in here.parents:
        return "is inside or contains the standards repository"
    if target.exists():
        if not target.is_dir():
            return "is not a folder"
        if not {p.name for p in target.iterdir()} <= KEPT:
            return "is not empty"
    return None


def name_problem(name, language, reserved):
    if not (PROJECT_NAME.fullmatch(name) and NAME_MIN <= len(name) <= NAME_MAX):
        return f"does not match {PROJECT_NAME_FORM} with {NAME_MIN} to {NAME_MAX} characters"
    if {name, name.replace("-", "_")} & set(reserved):
        return f"is a reserved word of {language}"
    return None


def module_ok(module):
    return (len(module) <= MODULE_MAX and MODULE_PATH.fullmatch(module) is not None
            and not any(MODULE_REFUSED.fullmatch(p) for p in module.split("/")))


def zig_fingerprint(identifier):
    """The compiler requires the CRC-32 of the name in the upper half and refuses
    0 and 0xffffffff in the lower half."""
    raw = identifier.encode("ascii")
    low = int.from_bytes(hashlib.sha256(raw).digest()[:4], "big")
    return zlib.crc32(raw) << 32 | (1 if low in (0, 0xffffffff) else low)


def renamed(text, name, module):
    """The text with the name of the project, in one pass."""
    identifier = name.replace("-", "_")
    new = {"example.com/starter-app": module, "starter-app": name,
           "starter_app": identifier, "STARTER_APP": identifier.upper()}
    return REPLACED.sub(lambda m: new[m.group()], text)


def project_files(files, options):
    """{path: (bytes, executable)} of the new project."""
    name = options.name
    module = options.module or f"example.com/{name}"
    out = {}
    for path, (text, executable) in files.items():
        if path == TEMPLATE_MANIFEST:
            continue
        text = renamed(text, name, module)
        if options.language == "zig" and path == "build.zig.zon":
            value = zig_fingerprint(name.replace("-", "_"))
            text = FINGERPRINT.sub(rf"\g<1>0x{value:x}", text)
        out[renamed(path, name, module)] = (text.encode("utf-8", "surrogateescape"),
                                            executable)
    return dict(sorted(out.items()))


class Creation:
    """What the command creates in a folder, so that a failure removes that and nothing
    else. Whatever exists already belongs to somebody else."""

    def __init__(self, target):
        self.target = target
        self.paths = []   # in the order of their creation

    def folder(self, path):
        if path != self.target.parent and not path.is_dir():
            self.folder(path.parent)
            path.mkdir()
            self.paths.append(path)

    def file(self, path, data, executable):
        self.folder(path.parent)
        with open(path, "xb") as f:   # never through a link, never over a file
            self.paths.append(path)
            f.write(data)
        if executable:
            path.chmod(path.stat().st_mode | 0o111)

    def write(self, files):
        for path, (data, executable) in files.items():
            self.file(self.target / path, data, executable)

    def install(self, install, allow_unreleased):
        """Run the installation; its new folders belong to the command."""
        added = [p for name in INSTALLED
                 if not os.path.lexists(p := self.target / name)]
        try:
            return install(self.target, allow_unreleased)
        finally:
            for top in added:
                if top.is_dir() and not top.is_symlink():
                    self.paths.append(top)
                    for folder, folders, names in os.walk(top):
                        self.paths += [Path(folder, n) for n in folders + names]

    def undo(self):
        """Remove what was created; return what could not be removed."""
        left = []
        for path in reversed(self.paths):
            try:
                if path.is_dir() and not path.is_symlink():
                    path.rmdir()
                elif os.path.lexists(path):
                    path.unlink()
            except OSError:
                if not any(path in p.parents for p in left):
                    left.append(path)
        return sorted(left)


def shell_word(text):
    """The text as one word of a POSIX shell, on one line."""
    if text.startswith("-"):
        text = f"./{text}"
    if text.isprintable():
        return shlex.quote(text)
    raw = os.fsencode(text)
    return "$'" + "".join(chr(b) if 32 <= b < 127 and b not in b"'\\" else f"\\{b:03o}"
                          for b in raw) + "'"


def next_steps(shown_dir, manifest):
    steps = [f"cd {shell_word(shown_dir)}", "git init, unless the folder is a clone"]
    if manifest["setup"]:
        steps.append(" && ".join(shlex.join(c) for c in manifest["setup"]))
    steps += [shlex.join(manifest["gate"]),
              "choose a licence, then replace the example; README.md says where"]
    return "\n".join(["next steps:", *(f"  {i}. {s}" for i, s in enumerate(steps, 1))])


def write_problem(options, cause, left):
    kept = ("nothing was kept" if not left else
            "could not be removed: " + ", ".join(shown(str(p)) for p in left))
    return (f"{shown(options.shown_dir)}: cannot be written ({plain(cause)}); fix: check "
            f"the folder; {kept}")


def plan_project(root, options, checkout_problem):
    """(manifest, files), or exit 1 with every finding of the arguments."""
    languages = template_languages(root)
    if languages is None:
        finding_exit([f"new-project: {checkout_problem(options.allow_unreleased)}"])
    if not languages:
        finding_exit(["new-project: this repository has no project templates; fix: use "
                      "a checkout of the company standards"])
    findings, manifest, files = [], None, {}
    if options.language not in languages:
        findings.append(f"--language {shown(options.language)} has no template; fix: "
                        f"use one of {', '.join(languages)}")
    else:
        files, problem = template_files(root, options.language)
        try:
            manifest = template_manifest(files.get(TEMPLATE_MANIFEST, ("[",))[0],
                                         options.language)
        except ValueError as e:
            problem = e
        if problem:
            findings.append(f"{PROJECTS}/{options.language}: {problem}; fix: run from a "
                            "complete checkout of the standards repository")
    try:
        problem = folder_problem(root, options.dir)
        if problem:
            findings.append(f"{shown(options.shown_dir)} {problem}; fix: name a new or "
                            "empty folder")
    except OSError as e:
        findings.append(write_problem(options, e.strerror or str(e), []))
    problem = name_problem(options.name, options.language,
                           manifest["reserved"] if manifest else [])
    if problem:
        findings.append(f"--name {shown(options.name)} {problem}; fix: choose another name")
    if options.module is not None and not module_ok(options.module):
        findings.append(f"--module {shown(options.module)} is not a module path; fix: use "
                        "the address of the repository, such as example.com/team/billing")
    problem = checkout_problem(options.allow_unreleased)
    if problem:
        findings.append(problem)
    if findings:
        finding_exit([f"new-project: {f}" for f in findings])
    return manifest, project_files(files, options)


def create_project(root, rest, checkout_problem, install):
    """The command new-project. `checkout_problem(allow_unreleased)` says why the
    standards cannot be installed, or None; `install(folder, allow_unreleased)`
    installs them and returns what was installed."""
    options = ProjectOptions(rest)
    manifest, files = plan_project(root, options, checkout_problem)
    creation = Creation(options.dir.parent.resolve() / options.dir.name)
    try:
        creation.write(files)
        installed = creation.install(install, options.allow_unreleased)
    except BaseException as e:
        left = creation.undo()
        if not isinstance(e, PROJECT_FAILURES):
            raise
        cause = str(e).removeprefix("error: ") or type(e).__name__
        finding_exit([f"new-project: {write_problem(options, cause, left)}"])
    sys.stdout.reconfigure(errors="backslashreplace")   # the project exists: say so
    for path in files:
        print(f"created: {path}")
    folder = options.shown_dir.rstrip("/") or "/"
    print(f"installed {installed} into {printed(folder)}/{VENDOR_DIR}")
    print(next_steps(options.shown_dir, manifest))
    sys.exit(0)
