# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Release tags and the files a release ships."""
import re
from pathlib import Path

from ..foundation import fail, git

NUM = r"(?:0|[1-9][0-9]*)"
PRE_ID = r"(?:0|[1-9][0-9]*|[0-9]*[A-Za-z-][0-9A-Za-z-]*)"
RELEASE_TAG = re.compile(rf"v({NUM})\.({NUM})\.({NUM})(?:-({PRE_ID}(?:\.{PRE_ID})*))?")


def release_key(tag):
    """SemVer 2.0.0 precedence of a release tag (use with RELEASE_TAG)."""
    m = RELEASE_TAG.fullmatch(tag)
    pre = m.group(4)
    ids = tuple((0, int(x), "") if x.isdigit() else (1, 0, x)
                for x in pre.split(".")) if pre else ()
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)),
            0 if pre else 1, ids)


def release_tag(source_root):
    """The highest SemVer release tag (vX.Y.Z[-pre]) on HEAD, or None."""
    out = git(source_root, "tag", "--points-at", "HEAD", "--list", "v[0-9]*") or ""
    tags = [t for t in out.splitlines() if RELEASE_TAG.fullmatch(t)]
    return max(tags, key=release_key) if tags else None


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
