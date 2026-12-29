# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The install command."""
import contextlib, io, json, shutil
from pathlib import Path

from ..bundle import lock_data, require_manifest
from ..foundation import LOCK, SOURCE_PREFIX, VENDOR_DIR, fail, git, read_inside, write
from ..releases import release_tag
from ..views import apply, require_view_roots
from .notes import view_notes
from .release import bundle_sources


class NotInstallable(Exception):
    """Why this checkout cannot be installed; `short` is the text without its path."""

    def __init__(self, text, short):
        super().__init__(text)
        self.short = short


def release_state(source_root, allow_unreleased):
    """(version, commit) of the checkout; NotInstallable when it is not clean, or
    no release and that is not allowed."""
    status = git(source_root, "status", "--porcelain")
    if status != "":
        raise NotInstallable(
            f"{source_root}: not a clean git checkout; commit or discard "
            "changes and rerun",
            "git cannot read the standards repository; fix: run from a complete checkout"
            if status is None else
            "the standards repository is not a clean checkout; fix: commit or discard "
            "its changes")
    commit = git(source_root, "rev-parse", "HEAD")
    version = release_tag(source_root)
    if not version:
        if not allow_unreleased:
            raise NotInstallable(
                "HEAD is not a release tag (vMAJOR.MINOR.PATCH); check out a "
                "tag or pass --allow-unreleased",
                "HEAD is no release; fix: check out a release tag, or pass "
                "--allow-unreleased")
        version = f"unreleased-{commit[:12]}"
    return version, commit


def checkout_problem(source_root, allow_unreleased):
    """The first reason why this checkout cannot be installed, or None."""
    try:
        release_state(source_root, allow_unreleased)
    except NotInstallable as e:
        return e.short
    said = io.StringIO()
    try:
        with contextlib.redirect_stdout(said):
            require_manifest(source_root / "standards", SOURCE_PREFIX)
            bundle_sources(source_root)
    except SystemExit as e:
        text = e.code if isinstance(e.code, str) else said.getvalue()
        cause = text.strip().split("\n")[0].removeprefix("error: ").split("; ")[0]
        return f"{cause}; fix: run from a complete checkout"
    return None


def install_quietly(source_root, target, allow_unreleased):
    """Install without the lines for each view; return what was installed."""
    with contextlib.redirect_stdout(io.StringIO()):
        return install(source_root, target, allow_unreleased)


def cmd_install(source_root, target, allow_unreleased):
    installed = install(source_root, target, allow_unreleased)
    print(f"installed {installed} into {target / VENDOR_DIR}")


def install(source_root, target, allow_unreleased):
    """Install the bundle into `target`; return its title, version, and commit."""
    m = require_manifest(source_root / "standards", SOURCE_PREFIX)
    if not target.is_dir():
        fail(f"target {target} is not a directory; pass a repository path")
    if target == source_root:
        fail("install into a consumer repository, not into the standards "
             "repository itself (use 'sync' here)")
    try:
        version, commit = release_state(source_root, allow_unreleased)
    except NotInstallable as e:
        fail(e)
    files = bundle_sources(source_root)
    require_view_roots(target)
    dest = target / VENDOR_DIR
    if dest.is_symlink():
        fail(f"{dest} is a symlink; remove it and rerun")
    if dest.exists():
        lock = dest / LOCK
        try:
            ours = json.loads(read_inside(target, lock)).get("source") == m.source
        except (OSError, ValueError):
            ours = False
        if not ours:
            fail(f"{dest} exists and was not installed by this script; "
                 "move it away and rerun")
        shutil.rmtree(dest)
    for name in files:
        out = dest / name
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source_root / "standards" / name, out)
    shutil.copy2(Path(__file__), dest / "standards.py")
    graph = source_root / "scripts" / "git-graph.py"
    if graph.is_file():
        shutil.copy2(graph, dest / "git-graph.py")
    shutil.copy2(source_root / "LICENSE-CODE", dest / "LICENSE-CODE")
    write(dest / LOCK, json.dumps(lock_data(dest, version, commit, m.source),
                                  indent=2) + "\n")
    apply(target, dest, f"{VENDOR_DIR}/", m, version, True, check=False,
          notes=view_notes(target, dest, f"{VENDOR_DIR}/"))
    return f"{m.title.lower()} {version} ({commit[:12]})"
