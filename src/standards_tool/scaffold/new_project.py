# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The files of a new project: a template of one language with another name."""
import hashlib, os, re, shlex, shutil, sys, zlib
from pathlib import Path

from ..formats import load_toml
from ..foundation import (
    TEMPLATES, VENDOR_DIR, finding_exit, git, git_exact, parse_options, plain, shown,
    usage_error,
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
    """The languages with a tracked manifest, sorted."""
    found = git(root, "ls-tree", "-r", "-z", "--name-only", "HEAD", "--",
                f"{PROJECTS}/", strip=False) or ""
    parts = [p.split("/") for p in found.split("\0")]
    return sorted(p[2] for p in parts if len(p) == 4 and p[3] == TEMPLATE_MANIFEST)


def template_files(root, language):
    """{path in the template: (text, executable)} as git holds them at HEAD. The
    text can hold undecodable bytes. ValueError names a path that is no file."""
    prefix, files = f"{PROJECTS}/{language}/", {}
    listed = git(root, "ls-tree", "-r", "-z", "HEAD", "--", prefix, strip=False) or ""
    for entry in filter(None, listed.split("\0")):
        head, path = entry.split("\t", 1)
        mode, _, blob = head.split()
        if mode not in ("100644", "100755"):
            raise ValueError(f"{shown(path)} is a symlink")
        text, _ = git_exact(root, "cat-file", "blob", blob)
        if text is None:
            raise ValueError(f"{shown(path)} is missing in git")
        files[path[len(prefix):]] = text, mode == "100755"
    return files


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
        "schema": data.get("schema") == 1,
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
    """Why the folder cannot become a project, or None."""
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


def write_project(target, files):
    target.mkdir(exist_ok=True)
    for path, (data, executable) in files.items():
        out = target / path
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "xb") as f:   # never through a link, never over a file
            f.write(data)
        if executable:
            out.chmod(out.stat().st_mode | 0o111)


def remove_project(target, kept, existed):
    """Remove what the command created; return what could not be removed."""
    left = []
    for path in sorted(target.iterdir()) if target.is_dir() else []:
        if path.name in kept:
            continue
        try:
            if path.is_dir() and not path.is_symlink():
                shutil.rmtree(path)
            else:
                path.unlink()
        except OSError:
            left.append(path)
    if not existed and not left and target.is_dir():
        try:
            target.rmdir()
        except OSError:
            left.append(target)
    return left


def next_steps(shown_dir, manifest):
    steps = [f"cd {shlex.quote(shown_dir)}", "git init, unless the folder is a clone"]
    if manifest["setup"]:
        steps.append(" && ".join(shlex.join(c) for c in manifest["setup"]))
    steps += [shlex.join(manifest["gate"]),
              "choose a licence, then replace the example; README.md says where"]
    return "\n".join(["next steps:", *(f"  {i}. {s}" for i, s in enumerate(steps, 1))])


def plan_project(root, options, checkout_problem):
    """(manifest, files), or exit 1 with every finding of the arguments."""
    languages = template_languages(root)
    if not languages:
        finding_exit(["new-project: this repository has no project templates; fix: use "
                      "a checkout of the company standards"])
    findings, manifest, files = [], None, {}
    if options.language not in languages:
        findings.append(f"--language {shown(options.language)} has no template; fix: "
                        f"use one of {', '.join(languages)}")
    else:
        try:
            files = template_files(root, options.language)
            manifest = template_manifest(files[TEMPLATE_MANIFEST][0], options.language)
        except ValueError as e:
            findings.append(f"{PROJECTS}/{options.language}: {e}; fix: run from a "
                            "complete checkout of the standards repository")
    problem = folder_problem(root, options.dir)
    if problem:
        findings.append(f"{shown(options.shown_dir)} {problem}; fix: name a new or empty "
                        "folder")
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
    target = options.dir.parent.resolve() / options.dir.name
    existed = target.is_dir()
    kept = {p.name for p in target.iterdir()} if existed else set()
    try:
        write_project(target, files)
        installed = install(target, options.allow_unreleased)
    except PROJECT_FAILURES as e:
        left = remove_project(target, kept, existed)
        cause = str(e).removeprefix("error: ") or type(e).__name__
        kept_text = ("nothing was kept" if not left else
                     "could not be removed: " + ", ".join(shown(str(p)) for p in left))
        finding_exit([f"new-project: {shown(options.shown_dir)}: cannot be written "
                      f"({plain(cause)}); fix: check the folder; {kept_text}"])
    for path in files:
        print(f"created: {path}")
    folder = options.shown_dir.rstrip("/") or "/"
    print(f"installed {installed} into {folder}/{VENDOR_DIR}")
    print(next_steps(options.shown_dir, manifest))
    sys.exit(0)
