# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Release tags: their form and their order."""
import re

from ..foundation import git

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
