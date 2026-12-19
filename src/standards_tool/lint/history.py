# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Checks of the bundle against a base ref."""
import re
from pathlib import Path

from ..bundle import standard_files
from ..foundation import git, read, split_code, strip_fences
from .rule_ids import BOLD_ID, RULE_ID, retired_and_former


def resolve_ref(root, ref):
    """Commit id of `ref`, or None. The ref follows --end-of-options, so it
    can never be read as a git option."""
    sha = git(root, "rev-parse", "-q", "--verify", "--end-of-options",
              f"{ref}^{{commit}}")
    return sha if sha and re.fullmatch(r"[0-9a-f]{40,64}", sha) else None


def ids_at(root, sha):
    """{rule ID: bundle-relative file} defined in the standards at a commit."""
    out = git(root, "ls-tree", "-r", "-z", "--name-only", sha, "--",
              "standards", strip=False)
    found = {}
    for path in sorted(f for f in (out or "").split("\0") if f.endswith(".md")):
        parts = Path(path).parts
        if "sources" in parts or "schemas" in parts:
            continue
        text = git(root, "show", f"{sha}:{path}", strip=False)
        if text is None:
            continue
        prose, _ = split_code(strip_fences(text))
        for hit in BOLD_ID.finditer(prose):
            if RULE_ID.fullmatch(hit.group(1)):
                found.setdefault(hit.group(1), path)
    return found


def lint_vanished_ids(root, bundle, sha, ref, problems):
    """lint.vanished-id (SAU-061)."""
    now, retired = set(), set()
    for path in standard_files(bundle):
        text = strip_fences(read(path))
        prose, _ = split_code(text)
        now |= {h.group(1) for h in BOLD_ID.finditer(prose)}
        r, f = retired_and_former(bundle, path, text, [])
        retired |= set(r) | f
    for rid, path in sorted(ids_at(root, sha).items()):
        if rid not in now and rid not in retired:
            problems.append(f"{path}: rule {rid} existed at {ref} and is "
                            "neither defined nor retired; fix: restore it or "
                            "list it under '## Retired rules'")


def lint_changelog(root, sha, ref, problems):
    """lint.changelog (SAU-062)."""
    diff = git(root, "diff", "--name-only", "--no-renames", "-z", sha, "--",
               "standards", "CHANGELOG.md", strip=False) or ""
    new = git(root, "ls-files", "-z", "--others", "--exclude-standard", "--",
              "standards", "CHANGELOG.md", strip=False) or ""
    changed = {f for f in (diff + new).split("\0") if f}
    if any(f.startswith("standards/") for f in changed) \
            and "CHANGELOG.md" not in changed:
        problems.append(f"CHANGELOG.md: standards/ changed against {ref} but "
                        "CHANGELOG.md did not; fix: add an entry under "
                        "[Unreleased]")
