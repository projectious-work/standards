# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The files of a bundle, on disk or in memory."""
import os, re
from pathlib import Path

from ..foundation import OUTSIDE, finding_exit, inside, read


def glob_regex(pattern):
    """Regular expression of a bundle glob: `*` and `?` stay inside one path
    segment, `**/` spans directories."""
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out += "(?:.+/)?"
            i += 3
        elif pattern[i] == "*":
            out += "[^/]*"
            i += 1
        elif pattern[i] == "?":
            out += "[^/]"
            i += 1
        else:
            out += re.escape(pattern[i])
            i += 1
    return re.compile(out)


class DiskSrc:
    """Files of a bundle directory, by bundle-relative POSIX name."""

    def __init__(self, root):
        self.root = root

    def read(self, name):
        return read(self.root / name)

    def has(self, name):
        p = self.root / name
        return p.is_file() and not p.is_symlink()

    def names(self):
        return sorted(p.relative_to(self.root).as_posix()
                      for p in self.root.rglob("*")
                      if p.is_file() and not p.is_symlink())

    def glob(self, pattern):
        rx = glob_regex(pattern)
        return [n for n in self.names() if rx.fullmatch(n)]


class MemSrc:
    """Files of a bundle held in memory: {name: text}."""

    def __init__(self, files):
        self.files = files

    def read(self, name):
        return self.files[name]

    def has(self, name):
        return name in self.files

    def names(self):
        return sorted(self.files)

    def glob(self, pattern):
        rx = glob_regex(pattern)
        return [n for n in self.names() if rx.fullmatch(n)]


def standard_files(bundle):
    """Markdown files of the bundle, excluding third-party sources/ and
    schemas/ (symlinks are not followed)."""
    return sorted(p for p in bundle.rglob("*.md")
                  if p.is_file() and not p.is_symlink()
                  and not {"sources", "schemas"} & set(p.relative_to(bundle).parts))


def links_outside(repo, start):
    """`start` and the files and directories below it that a symlink leads out
    of `repo`, in order. A link to nothing cannot be read and is left out."""
    found = [start]
    if not start.is_symlink():
        found += [Path(d, n) for d, dirs, files in os.walk(start) for n in dirs + files]
    return sorted(p for p in found
                  if p.is_symlink() and os.path.exists(p) and not inside(repo, p))


def require_inside(repo, *names):
    """Refuse a link that leads out of `repo` in the named files and directories
    of the bundle, before anything of them is read (STA-051)."""
    outside = [p.relative_to(repo).as_posix()
               for n in names for p in links_outside(repo, repo / n)]
    if outside:
        finding_exit([f"{n}: {OUTSIDE}" for n in outside])


def rel(bundle, path):
    return path.relative_to(bundle).as_posix()
