# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The install command."""
import json, shutil
from pathlib import Path

from ..bundle import lock_data, require_manifest
from ..foundation import LOCK, SOURCE_PREFIX, VENDOR_DIR, fail, git, read_inside, write
from ..releases import release_tag
from ..repository import setting_notes
from ..views import apply, require_view_roots
from .release import bundle_sources


def cmd_install(source_root, target, allow_unreleased):
    m = require_manifest(source_root / "standards", SOURCE_PREFIX)
    if not target.is_dir():
        fail(f"target {target} is not a directory; pass a repository path")
    if target == source_root:
        fail("install into a consumer repository, not into the standards "
             "repository itself (use 'sync' here)")
    if git(source_root, "status", "--porcelain") != "":
        fail(f"{source_root}: not a clean git checkout; commit or discard "
             "changes and rerun")
    commit = git(source_root, "rev-parse", "HEAD")
    version = release_tag(source_root)
    if not version:
        if not allow_unreleased:
            fail("HEAD is not a release tag (vMAJOR.MINOR.PATCH); check out a "
                 "tag or pass --allow-unreleased")
        version = f"unreleased-{commit[:12]}"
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
          notes=setting_notes(target, dest))
    print(f"installed {m.title.lower()} {version} ({commit[:12]}) "
          f"into {target / VENDOR_DIR}")
