# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Frozen versions and their immutability."""
import os, re

from ..formats import load_toml
from ..foundation import SPEC_ROOT, digest, fail, git, read
from .versions import (
    LEGACY_SPEC_ROOT, SPEC_META, control_names, spec_files, version_files,
)


def freeze_lines(vdir):
    return "".join(f"{digest(vdir / f)}  {f}\n" for f in spec_files(vdir))


def parse_freeze(text):
    entries = {}
    for line in text.splitlines():
        line = line.rstrip("\r")
        m = re.match(r"([0-9a-f]{64}) [ *](.+)$", line)
        if m:
            entries[m.group(2)] = m.group(1)
        elif line.strip():
            entries[f"<malformed line: {line}>"] = ""
    return entries


def tree_blobs(repo, rev, path):
    """{relative path: blob id} of <rev>:<path>, or None if absent."""
    out = git(repo, "ls-tree", "-r", "-z", f"{rev}:{path}", strip=False)
    if out is None:
        return None
    blobs = {}
    for entry in out.split("\0"):
        if entry:
            meta, name = entry.split("\t", 1)
            blobs[name] = meta.split()[2]
    return blobs


def dir_blobs(repo, vdir):
    """{relative path: blob id} of the working-tree directory, hashed as Git
    would store it, so it compares with tree_blobs wherever the tree lived.
    Only files Git tracks or would track count; a symlink hashes as its
    target path, as Git stores it."""
    files = version_files(vdir)
    regular = [f for f in files if not (vdir / f).is_symlink()]
    blobs = {}
    if regular:
        # --stdin-paths reads paths relative to the top of the work tree.
        prefix = git(vdir, "rev-parse", "--show-prefix", strip=False)
        out = None if prefix is None else git(
            vdir, "hash-object", "--stdin-paths",
            stdin="".join(f"{prefix.strip()}{f}\n" for f in regular))
        if out is None or len(out.split()) != len(regular):
            fail(f"cannot hash {vdir}; run check-specs inside a Git repository")
        blobs.update(zip(regular, out.split()))
    for f in files:
        if (vdir / f).is_symlink():
            blobs[f] = git(vdir, "hash-object", "--stdin", "--no-filters",
                           stdin=os.readlink(vdir / f))
    return blobs


def stored_version(repo, rev, slug, n):
    """Blobs of a version directory at rev, under docs/specs/ or spec/."""
    for base in (SPEC_ROOT, LEGACY_SPEC_ROOT):
        blobs = tree_blobs(repo, rev, f"{base}/{slug}/v{n}")
        if blobs is not None:
            return blobs
    return None


def base_versions(root, base):
    """{(slug, n): {'path', 'frozen'}} for version directories at base."""
    if git(root, "rev-parse", "-q", "--verify", f"{base}^{{commit}}") is None:
        fail(f"--base {base}: unknown ref; fix: pass an existing branch, tag, "
             "or commit")
    listing = git(root, "ls-tree", "-r", "-z", "--name-only", base, "--",
                  SPEC_ROOT, LEGACY_SPEC_ROOT, strip=False) or ""
    found = {}
    for line in listing.split("\0"):
        m = re.match(rf"({SPEC_ROOT}|{LEGACY_SPEC_ROOT})/([^/]+)/v([1-9][0-9]*)/(.+)\Z",
                     line, re.S)
        if not m:
            continue
        key = (m.group(2), int(m.group(3)))
        path = f"{m.group(1)}/{key[0]}/v{key[1]}"
        info = found.setdefault(key, {"path": path, "frozen": False})
        if m.group(1) == SPEC_ROOT:
            info["path"] = path
        if m.group(4) == "SPEC.toml":
            try:
                meta = load_toml(git(root, "show", f"{base}:{line}") or "")
            except ValueError:
                continue
            if meta.get("status") == "frozen":
                info["frozen"] = True
    return found


def frozen_before_architecture(root, slug, n):
    """True when the freeze tag spec/<slug>/v<N> exists and its commit holds
    no architecture specification: the version was settled before the
    repository had one, so it keeps the basis it was frozen with."""
    tag = f"refs/tags/spec/{slug}/v{n}"
    if git(root, "rev-parse", "-q", "--verify", f"{tag}^{{commit}}") is None:
        return False
    listing = git(root, "ls-tree", "-r", "-z", "--name-only", tag, "--",
                  SPEC_ROOT, LEGACY_SPEC_ROOT, strip=False) or ""
    for path in listing.split("\0"):
        if not path.endswith("/SPEC.toml"):
            continue
        try:
            meta = load_toml(git(root, "show", f"{tag}:{path}") or "")
        except ValueError:
            continue
        if meta.get("kind") == "architecture":
            return False
    return True


def at_release_commit(root):
    """True on a release commit (GIT-035), where every tag must exist."""
    title = git(root, "log", "-1", "--format=%s") or ""
    return title.startswith("chore(release):")


def check_frozen_state(root, v, require_tag, errors, warnings):
    where, vdir, slug, n = v["where"], v["dir"], v["slug"], v["n"]
    freeze = vdir / "FREEZE.sha256"
    if v["status"] == "draft" and freeze.exists():
        errors.append(f"{where}: draft must not contain FREEZE.sha256")
    if v["status"] != "frozen":
        return
    if not freeze.is_file():
        errors.append(f"{where}: frozen but FREEZE.sha256 is missing")
    elif parse_freeze(read(freeze)) != parse_freeze(freeze_lines(vdir)):
        errors.append(f"{where}: files do not match FREEZE.sha256")
    tag = f"spec/{slug}/v{n}"
    if not require_tag:
        return
    if git(root, "rev-parse", "-q", "--verify", f"refs/tags/{tag}") is None:
        found = errors if at_release_commit(root) else warnings
        found.append(f"{where}: tag {tag} is missing; fix: run `git fetch "
                     "--tags`; if the tag does not exist, tag the freeze "
                     "squash commit before the next release")
        return
    stored = stored_version(root, tag, slug, n)
    if stored is None:
        errors.append(f"{where}: tag {tag} does not contain the version "
                      f"directory under {SPEC_ROOT}/ or {LEGACY_SPEC_ROOT}/")
    elif stored != dir_blobs(root, vdir):
        errors.append(f"{where}: content differs from tag {tag}")


def check_changes(v, errors):
    where, vdir, n = v["where"], v["dir"], v["n"]
    if n == 1:
        return
    changes, prev = vdir / "CHANGES.md", vdir.parent / f"v{n - 1}"
    if not changes.is_file():
        errors.append(f"{where}: missing CHANGES.md")
        return
    if not prev.is_dir():
        return
    listed = set(re.findall(r"`([^`]+)`", read(changes)))
    a, b = set(spec_files(prev)), set(spec_files(vdir))
    differ = {f for f in a | b if f not in SPEC_META and
              (f not in a or f not in b or digest(prev / f) != digest(vdir / f))}
    for f in sorted(differ - listed):
        errors.append(f"{where}/CHANGES.md: does not list changed file {f}")
    for f in sorted((listed & (a | b)) - differ - SPEC_META):
        errors.append(f"{where}/CHANGES.md: lists unchanged file {f}")


def check_against_base(root, base, at_base, errors):
    """No version directory is deleted; no version frozen at base changes.
    A version moved from spec/ to docs/specs/ unchanged is neither."""
    for (slug, n), info in sorted(at_base.items()):
        vdir = root / SPEC_ROOT / slug / f"v{n}"
        where = f"{SPEC_ROOT}/{slug}/v{n}"
        if not vdir.is_dir() and info["path"].startswith(LEGACY_SPEC_ROOT + "/") \
                and (root / info["path"]).is_dir():
            continue  # not migrated yet; reported as a legacy spec/ root
        if vdir.is_dir() and control_names(vdir):
            continue  # reported by scan_specs; cannot be hashed
        if not vdir.is_dir():
            errors.append(f"{where}: exists at {base} ({info['path']}) but was "
                          "deleted; fix: restore it, versions are never deleted")
        elif info["frozen"] and tree_blobs(root, base, info["path"]) != \
                dir_blobs(root, vdir):
            errors.append(f"{where}: frozen at {base} but changed; fix: revert "
                          "it and create the next version instead")
