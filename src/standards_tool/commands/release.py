# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The files a release ships."""
from pathlib import Path

from ..foundation import fail, git

def bundle_sources(source_root):
    """Bundle-relative paths of the files Git tracks under standards/.
    Ignored or untracked files are never vendored; symlinks are refused."""
    out = git(source_root, "ls-files", "-z", "--", "standards", strip=False)
    if out is None:
        fail(f"{source_root}: cannot list standards/ with git ls-files; run "
             "install from a git checkout of the standards repository")
    files = []
    for name in sorted(f for f in out.split("\0") if f):
        path = source_root / name
        if path.is_symlink() or not path.is_file():
            fail(f"{name}: not a regular file (symlink or missing); fix: "
                 "replace it with a regular file in the standards repository")
        files.append(Path(name).relative_to("standards").as_posix())
    if not files:
        fail(f"{source_root}/standards: no tracked files; run install from a "
             "checkout of the standards repository")
    return files
