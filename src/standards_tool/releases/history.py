# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The merged release as git holds it: its commit, its line, and its files."""
import re

from ..foundation import git, shown

REMOTE_LINES = "refs/remotes/origin/"
LOCAL_LINES = "refs/heads/"
RELEASE_TITLE = re.compile(r"chore\(release\): (v\S+)(?: \(#[0-9]+\))?")


def release_lines(repo):
    """[(name, commit)] of main and the lts/* lines, main first. The branches
    of the remote `origin` count when they exist, because only they show what
    was merged there; else the local ones."""
    for root in (REMOTE_LINES, LOCAL_LINES):
        out = git(repo, "for-each-ref", "--format=%(refname) %(objectname)",
                  f"{root}main", f"{root}lts/") or ""
        lines = [line.split(" ") for line in out.splitlines()]
        if lines:
            shown_root = root.removeprefix("refs/remotes/").removeprefix("refs/heads/")
            return sorted(((shown_root + shown(ref.removeprefix(root)), sha)
                           for ref, sha in lines),
                          key=lambda x: (not x[0].endswith("main"), x[0]))
    return []


def merged_releases(repo, tip):
    """[(version, commit, parents)] of the commits titled as a release on the
    first-parent history of a commit, newest first."""
    out = git(repo, "rev-list", "--first-parent", "--format=tformat:%H%x09%P%x09%s",
              tip) or ""
    releases = []
    for entry in out.split("\n"):
        sha, tab, rest = entry.partition("\t")
        parents, _, subject = rest.partition("\t")
        m = RELEASE_TITLE.fullmatch(subject) if tab else None
        if m:
            releases.append((m.group(1), sha, parents.split()))
    return releases


def release_commits(repo, version, lines):
    """{commit: (line, parents)}: the newest commit of each line that is titled
    as the release. A commit on several lines counts for the first."""
    found = {}
    for name, tip in lines:
        for title, sha, parents in merged_releases(repo, tip):
            if title == version:
                found.setdefault(sha, (name, parents))
                break
    return found


def files_between(repo, old, new):
    """Paths that differ between the trees of two commits."""
    out = git(repo, "diff-tree", "-r", "-z", "--name-only", "--no-renames", old, new,
              strip=False)
    return None if out is None else sorted(set(out.split("\0")) - {""})


def file_at(repo, commit, path):
    """Text of a file at a commit, or None."""
    return git(repo, "cat-file", "blob", f"{commit}:{path}", strip=False)
