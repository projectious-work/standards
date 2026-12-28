#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Try the project templates: do their checks pass, and do they find a mistake?

For each language, the script creates a project with each name of TRIAL_NAMES in a
temporary folder, sets it up, and runs its checks and the check of the standards. In
one project it then plants the fault of the manifest and runs the checks again; they
must fail and name the fault.

Usage: python3 scripts/check-templates.py [<language>...]

It needs a network and the programs that each manifest names, and it runs downloaded
packages with your rights. Commit first: a project gets the files of HEAD. Exit
codes: 0 every template passed, 1 one failed or was not checked, 2 usage error.
"""
import os, shutil, subprocess, sys, tempfile, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECTS = ROOT / "templates" / "projects"
TRIAL_NAMES = ("ab", "billing-api", "customer-relations-archive-app")
FAULT_NAME = "billing-api"


def run(command, folder):
    """(succeeded, output) of a command, both streams together."""
    try:
        done = subprocess.run(command, cwd=folder, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    except OSError as error:
        return False, f"{command[0]}: {error}\n"
    return done.returncode == 0, done.stdout.decode("utf-8", "replace")


def renamed(text, name):
    """As new-project replaces the name; a fault holds no module path."""
    identifier = name.replace("-", "_")
    return (text.replace("starter-app", name).replace("starter_app", identifier)
            .replace("STARTER_APP", identifier.upper()))


def plant(folder, fault, name):
    path = folder / renamed(fault["file"], name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(renamed(fault["content"], name), encoding="utf-8")


def try_name(language, manifest, name, folder):
    """None if the project passed, else the step that failed and its output."""
    tool = [sys.executable, str(ROOT / "scripts" / "standards.py"), "new-project"]
    steps = [("new-project", [*tool, str(folder), "--language", language, "--name", name,
                              "--allow-unreleased"], ROOT),
             ("git init", ["git", "init", "--quiet"], folder),
             *(("setup", command, folder) for command in manifest["setup"]),
             ("gate", manifest["gate"], folder),
             ("standards check", [sys.executable, ".standards/standards.py", "check"],
              folder)]
    for step, command, where in steps:
        passed, output = run(command, where)
        if not passed:
            return step, output
    if name == FAULT_NAME:
        plant(folder, manifest["fault"], name)
        passed, output = run(manifest["gate"], folder)
        if passed or manifest["fault"]["reports"] not in output:
            return "planted fault", output
    return None


def try_language(language, workplace):
    """True if the template passed; prints its line."""
    manifest = tomllib.loads(
        (PROJECTS / language / "template.toml").read_text(encoding="utf-8"))
    missing = [p for p in manifest["needs"] if shutil.which(p) is None]
    if missing:
        print(f"{language}: not checked, needs {', '.join(missing)}", flush=True)
        return False
    for name in TRIAL_NAMES:
        folder = workplace / f"{language}-{name}"
        failure = try_name(language, manifest, name, folder)
        if failure:
            step, output = failure
            print(output, end="" if output.endswith("\n") else "\n")
            print(f"{language}: failed at {step} with the name {name}; fix: read the "
                  f"output above; kept: {folder}", flush=True)
            return False
        remove(folder)
    print(f"{language}: ok ({len(TRIAL_NAMES)} names, planted fault found)", flush=True)
    return True


def remove(folder):
    """Remove a project. Go writes folders that nobody may change, so they become
    writable first; a link is never followed."""
    for path, folders, _ in os.walk(folder):
        for name in folders:
            inner = Path(path, name)
            if not inner.is_symlink():
                inner.chmod(0o755)
    shutil.rmtree(folder, ignore_errors=True)
    if folder.exists():
        print(f"warning: {folder} could not be removed", file=sys.stderr, flush=True)


def main(arguments):
    known = sorted(p.parent.name for p in PROJECTS.glob("*/template.toml"))
    languages = arguments or known
    unknown = [a for a in languages if a not in known]
    if unknown or not known:
        print(f"usage: check-templates.py [<language>...]\nerror: unknown language "
              f"{', '.join(map(ascii, unknown))}; expected: {', '.join(known)}",
              file=sys.stderr)
        return 2
    clean, output = run(["git", "status", "--porcelain"], ROOT)
    if not clean or output:
        print("error: new-project: the standards repository is not a clean checkout; "
              "fix: commit or discard its changes")
        return 1
    workplace = Path(tempfile.mkdtemp(prefix="templates-"))
    passed = sum(try_language(language, workplace) for language in dict.fromkeys(languages))
    print(f"templates: {passed} of {len(dict.fromkeys(languages))} passed")
    if not any(workplace.iterdir()):
        workplace.rmdir()
    return 0 if passed == len(dict.fromkeys(languages)) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
