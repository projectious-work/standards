# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The lock file of a vendored bundle."""

from ..foundation import LOCK, VENDOR_DIR, digest, git


def bundle_files(bundle):
    return sorted(p for p in bundle.rglob("*")
                  if p.is_file() and p.name != LOCK and "__pycache__" not in p.parts)


def lock_data(bundle, version, commit, source):
    return {"source": source, "version": version, "commit": commit,
            "files": {p.relative_to(bundle).as_posix(): digest(p)
                      for p in bundle_files(bundle)}}


def ignored_files(bundle):
    """Bundle-relative paths that Git ignores (for example .DS_Store);
    empty outside a Git work tree."""
    out = git(bundle, "ls-files", "-z", "--others", "--ignored",
              "--exclude-standard", "--", ".", strip=False)
    return {f for f in (out or "").split("\0") if f}


def verify_lock(bundle, lock):
    ok = True
    actual = lock_data(bundle, lock["version"], lock["commit"],
                       lock.get("source"))["files"]
    extra = set(actual) - set(lock["files"])
    if extra:
        for name in extra & ignored_files(bundle):
            del actual[name]
    for name in sorted(set(lock["files"]) | set(actual)):
        if lock["files"].get(name) != actual.get(name):
            print(f"modified: {VENDOR_DIR}/{name}; fix: reinstall a release")
            ok = False
    return ok
