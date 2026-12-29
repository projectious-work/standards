# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Shared helpers of the tests: a temporary copy of the repository.

The copy gets the text fixes that the standards repository needs for the new
lints (a Purpose-and-scope heading, the anchor line, the meta-standard and
its prefix row) when the working tree does not have them yet, so the tests
do not depend on the order in which those text changes merge.
"""
import importlib.util, os, re, shutil, subprocess, tomllib
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
REPO = SCRIPTS.parent
FIXTURES = Path(__file__).resolve().parent / "fixtures"

_spec = importlib.util.spec_from_file_location("standards", SCRIPTS / "standards.py")
standards = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(standards)

GIT_ENV = {
    "GIT_AUTHOR_NAME": "test", "GIT_AUTHOR_EMAIL": "test@example.invalid",
    "GIT_COMMITTER_NAME": "test", "GIT_COMMITTER_EMAIL": "test@example.invalid",
    "GIT_AUTHOR_DATE": "2026-01-01T00:00:00Z",
    "GIT_COMMITTER_DATE": "2026-01-01T00:00:00Z",
    "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
    # Newer git packs a repository in the background after a commit; a copy made meanwhile fails.
    "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "maintenance.auto", "GIT_CONFIG_VALUE_0": "false",
}

RENAMES = {
    "host-gated-release-conformance.md": "## Purpose\n",
    "human-controlled-host-phase-execution.md": "## Purpose and applicability\n",
    "software-verification-and-release-engineering.md":
        "## Purpose and relationship to branching\n",
}


def git(repo, *args, check=True):
    return subprocess.run(
        ["git", "-C", str(repo), "-c", "commit.gpgsign=false",
         "-c", "tag.gpgsign=false", *args],
        check=check, capture_output=True, text=True, env={**os.environ, **GIT_ENV})


def init_repo(path):
    path.mkdir(parents=True, exist_ok=True)
    git(path, "init", "-q", "-b", "main")


def commit_all(repo, message="change"):
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "--allow-empty", "-m", message)


def catalog(std):
    return tomllib.loads((std / "bundle.toml").read_text())["anchors"]["catalog"]


def fixup_standards(std):
    """Apply, idempotently, the text changes for SAU-058 and SAU-059 and add
    the meta-standard fixture when the standard is not there yet."""
    for name, old in RENAMES.items():
        p = std / name
        text = p.read_text()
        if old in text:
            p.write_text(text.replace(old, "## Purpose and scope\n", 1))
    p = std / "compatibility-and-machine-interfaces.md"
    text = p.read_text()
    link = f"[Semantic Anchors]({catalog(std)})"
    if link not in text:
        line = f"Terms in *italics* are {link}.\n\n"
        text = text.replace("## Agent briefing", line + "## Agent briefing", 1) \
            if "\n## Agent briefing" in text else text + "\n" + line
        p.write_text(text)
    design = std / "standard-design.md"
    if not design.exists():
        shutil.copy2(FIXTURES / "standard-design.md", design)
    readme = std / "README.md"
    text = readme.read_text()
    if "| `standard-design.md` | `STD` |" not in text:
        row = "| `standard-design.md` | `STD` |\n"
        lines = text.splitlines(keepends=True)
        head = next(i for i, l in enumerate(lines) if l.strip() == "| File | Prefix |")
        pos = head + 2
        while pos < len(lines) and lines[pos].lstrip().startswith("|") and \
                lines[pos].split("|")[1].strip().strip("`") < "standard-design.md":
            pos += 1
        lines.insert(pos, row)
        readme.write_text("".join(lines))


def copy_standards(dest):
    shutil.copytree(REPO / "standards", dest, symlinks=True,
                    ignore=shutil.ignore_patterns("__pycache__"))
    fixup_standards(dest)


def copy_repo(dest, with_git=True):
    """A copy of the repository (templates, scripts, standards, generated
    views) at `dest`, text fixes applied; committed on main when with_git."""
    # Copy what git tracks or would track, so ignored local state (sockets,
    # editor and container files) never enters the copy.
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=REPO, capture_output=True, check=True).stdout.decode().split("\0")
    skip = {".git", "__pycache__", "tmp", ".DS_Store", "golden"}
    for name in filter(None, listed):
        rel_path = Path(name)
        src = REPO / rel_path
        if skip & set(rel_path.parts) or not (src.is_file() or src.is_symlink()):
            continue
        target = Path(dest) / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        if src.is_symlink():
            os.symlink(os.readlink(src), target)
        else:
            shutil.copy2(src, target)
    fixup_standards(dest / "standards")
    r = run(dest / "scripts/standards.py", "sync", cwd=dest)
    if r.returncode != 0:
        raise RuntimeError(f"sync of the test copy failed: {r.stdout}{r.stderr}")
    if with_git:
        init_repo(dest)
        commit_all(dest, "base")
    return dest


def run(script, *args, cwd=None, env=None):
    return subprocess.run([os.sys.executable, str(script), *args], cwd=cwd,
                          capture_output=True, text=True,
                          env={**os.environ, **GIT_ENV, **(env or {})})


def tree_hash(root):
    """{relative path: bytes or link target} of a tree, .git left out."""
    out = {}
    for p in sorted(Path(root).rglob("*")):
        if ".git" in p.relative_to(root).parts:
            continue
        r = p.relative_to(root).as_posix()
        if p.is_symlink():
            out[r] = ("link", os.readlink(p))
        elif p.is_file():
            out[r] = p.read_bytes()
    return out


QUESTIONS = ("figures", "options", "plan", "concept", "incident", "running", "architecture",
             "module", "network", "data", "process", "messages", "code", "breaking", "costs")
REASONS = ("architecture", "module", "network", "data", "process", "messages", "breaking")
DRAWING = """\
[[node]]
id = "shop"
name = "Shop"
column = 0
row = 0
"""
SUMMARY = """\
# A shop that works

## In short

Customers can buy again.

## What changes

| Topic | Before | After |
|---|---|---|
| Order | By e-mail | In the shop |

## What it looks like

```text
$ buy
paid
```

## What you decide

| Point | What it means |
|---|---|
| Cost | 20 euros a month |

## Promises

| Promise | Kept by |
|---|---|
| The shop works | `SHP-001` |

## The contract in prose

The shop takes orders.
"""
OVERVIEW = """
## Goal

Sell.

## Scope and non-goals

No refunds.

## Success criteria

Ten orders a day.

## Assumptions and dependencies

None.

## Decisions and alternatives

None.

## Risks

| Risk | Level | Response |
|---|---|---|
| Nobody buys | low | Advertise |

## Open points

None.

## Release and rollback

Switch it on, switch it off.
"""
QUALITY = "\n## Quality\n\nReliability: one failure a year.\n"
VERIFICATION = """
## Verification

| Requirements | Method | Proof |
|---|---|---|
| `SHP-001` | test | V1 |
"""


def readable(kind):
    """The end of SPEC.toml of a small version: each answer, and the views they need."""
    answers = {q: '"Nothing changes."' if q in REASONS else "false" for q in QUESTIONS}
    views = '\n[[view]]\nkind = "screen"\nnone = "Nobody sees it."\n'
    if kind == "architecture":
        answers["architecture"] = "true"
        views += "".join(f'\n[[view]]\nkind = "{k}"\ntitle = "The {k}"\ncaption = "One box."\n'
                         f'file = "diagrams/{k}.toml"\nalt = "The shop."\n'
                         for k in ("context", "container"))
    return "\n[answers]\n" + "".join(f"{q} = {v}\n" for q, v in answers.items()) + views
