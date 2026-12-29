# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Reading, writing, and confining file access to a root."""
import hashlib, os
from pathlib import Path


def read(path):
    return path.read_text(encoding="utf-8")


def write(path, text):
    path.write_text(text, encoding="utf-8", newline="\n")


def inside(repo, path):
    """True when path, after resolving symlinks, lies within repo."""
    return path.resolve().is_relative_to(repo.resolve())


NOT_UTF8 = "not UTF-8 text; fix: save it as UTF-8"

def read_inside(repo, path):
    """The text of a file of `repo`; ValueError when it lies outside (SEC-007)."""
    if not inside(repo, path):
        raise ValueError(OUTSIDE)
    return read(path)


OUTSIDE = ("resolves outside the repository; fix: replace the symlink with a "
           "file inside the repository (SEC-007)")


def read_bytes(name, limit):
    """The bytes of a file that a caller names; None when it is missing, no regular
    file, not readable, or larger than the limit."""
    try:
        path = Path(name)
        if not path.is_file() or path.stat().st_size > limit:
            return None
        return path.read_bytes()
    except (OSError, ValueError):
        return None


def links_outside(repo, start):
    """`start` and the paths below it that a symlink leads out of `repo`, in
    order; directories behind a link inside `repo` count as below. A link to
    nothing and a directory without access cannot be read and are left out."""
    found, seen, todo = [], set(), [start]
    while todo:
        path = todo.pop()
        if path.is_symlink() and os.path.exists(path) and not inside(repo, path):
            found.append(path)
        elif os.path.isdir(path) and os.path.realpath(path) not in seen:
            seen.add(os.path.realpath(path))
            try:
                todo += [path / name for name in os.listdir(path)]
            except OSError:
                continue
    return sorted(found)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


SYMLINK_CAUSE = "write target is a symlink or leaves the root"
SYMLINK_FIX = "replace it with a regular file or directory"


def symlink_finding(path):
    return f"{path}: {SYMLINK_CAUSE}; fix: {SYMLINK_FIX}"


def unsafe_target(root, path):
    """True when `path` or one of its parents below `root` is a symlink, or
    when it resolves outside `root` (SAU-036)."""
    cur = root
    try:
        parts = path.relative_to(root).parts
    except ValueError:
        return True
    for part in parts:
        cur = cur / part
        if cur.is_symlink():
            return True
    return not path.resolve().is_relative_to(root.resolve())
