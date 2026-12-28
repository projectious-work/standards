# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Specification directories and their files."""
import os, re
from pathlib import Path

from ..formats import load_toml
from ..foundation import SPEC_ROOT, git, links_outside, read

LEGACY_SPEC_ROOT = "spec"
SLUG = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")  # use fullmatch
VERSION_DIR = re.compile(r"v([1-9][0-9]*)")
SPEC_REQUIRED = ["SPEC.toml", "requirements.md", "journeys.md", "overview.md"]
SPEC_META = {"SPEC.toml", "CHANGES.md", "FREEZE.sha256"}
CATALOG_SUFFIXES = (".toml", ".yaml", ".yml", ".json")


def version_files(vdir):
    """Paths (relative, POSIX) of the files of a version directory that Git
    tracks or would track: ignored files such as .DS_Store are left out.
    Outside a Git work tree, every file below vdir. Includes symlinks."""
    out = git(vdir, "ls-files", "-z", "--cached", "--others",
              "--exclude-standard", "--", ".", strip=False)
    if out is None:
        return sorted(p.relative_to(vdir).as_posix() for p in vdir.rglob("*")
                      if p.is_file() or p.is_symlink())
    return sorted({f for f in out.split("\0") if f and
                   ((vdir / f).is_symlink() or (vdir / f).is_file())})


def spec_files(vdir):
    """Regular files of a version directory except its FREEZE.sha256."""
    return [f for f in version_files(vdir)
            if f != "FREEZE.sha256" and not (vdir / f).is_symlink()]


CONTROL = re.compile(r"[\x00-\x1f\x7f]")


def control_names(vdir):
    """Relative paths below vdir whose name contains a control character
    (FREEZE.sha256 and `git hash-object --stdin-paths` cannot carry them)."""
    found = []
    for top, dirs, files in os.walk(vdir):
        for name in dirs + files:
            if CONTROL.search(name):
                found.append((Path(top) / name).relative_to(vdir).as_posix())
    return sorted(found)


def symlinks_in(vdir):
    """Symlinks anywhere below vdir, relative POSIX paths (not followed)."""
    found = []
    for top, dirs, files in os.walk(vdir):
        for name in dirs + files:
            p = Path(top) / name
            if p.is_symlink():
                found.append(p.relative_to(vdir).as_posix())
    return sorted(found)


def legacy_spec_dirs(root):
    legacy = root / LEGACY_SPEC_ROOT
    if not legacy.is_dir():
        return []
    return sorted(p.name for p in legacy.iterdir() if p.is_dir() and any(
        q.is_dir() and VERSION_DIR.fullmatch(q.name) for q in p.iterdir()))


SPEC_SYMLINK_FIX = ("fix: replace it with a regular file or directory; "
                    "specifications contain no symlinks (SEC-007)")


def scan_specs(root, errors):
    """Return {slug: [N, ...]} of well-formed slug and version directories.
    Symlinked slug or version directories are reported and skipped, and so are
    versions with a link that leads out of the repository."""
    spec_root, slugs = root / SPEC_ROOT, {}
    parts = Path(SPEC_ROOT).parts
    for i in range(1, len(parts) + 1):
        link = "/".join(parts[:i])
        if (root / link).is_symlink():
            errors.append(f"{link}: is a symlink; {SPEC_SYMLINK_FIX}")
            return slugs
    if not spec_root.is_dir():
        return slugs
    for sdir in sorted(spec_root.iterdir()):
        where = f"{SPEC_ROOT}/{sdir.name}"
        if sdir.is_symlink():
            errors.append(f"{where}: is a symlink; {SPEC_SYMLINK_FIX}")
            continue
        if not sdir.is_dir():
            errors.append(f"{where}: unexpected file; fix: {SPEC_ROOT}/ holds "
                          "only slug directories")
            continue
        if not SLUG.fullmatch(sdir.name) or re.search(r"-v[0-9]+\Z", sdir.name):
            errors.append(f"{where}: invalid slug; fix: use lowercase words "
                          "joined by '-', not ending in -v<N>")
            continue
        entries = sorted(sdir.iterdir())
        for p in entries:
            if p.is_symlink():
                errors.append(f"{where}/{p.name}: is a symlink; {SPEC_SYMLINK_FIX}")
        is_version = [p for p in entries if not p.is_symlink() and p.is_dir()
                      and VERSION_DIR.fullmatch(p.name)]
        versions = sorted(int(p.name[1:]) for p in is_version)
        others = sorted(p.name for p in entries
                        if p not in is_version and not p.is_symlink())
        if others:
            errors.append(f"{where}: unexpected entries {others}; fix: a slug "
                          "directory holds only v1 ... vN")
        if versions != list(range(1, len(versions) + 1)):
            errors.append(f"{where}: versions {['v%d' % n for n in versions]} "
                          "must be v1..vN without gaps")
        for n in versions:
            for link in symlinks_in(sdir / f"v{n}"):
                errors.append(f"{where}/v{n}/{link}: is a symlink; {SPEC_SYMLINK_FIX}")
        bad = {n: control_names(sdir / f"v{n}") for n in versions}
        bad = {n: names for n, names in bad.items() if names}
        for n, names in bad.items():
            for name in names:
                errors.append(f"{where}/v{n}/{name!r}: file name contains a "
                              "control character; fix: rename it (file names "
                              "in specifications are printable)")
        slugs[sdir.name] = [n for n in versions if n not in bad
                            and not links_outside(root, sdir / f"v{n}")]
    return slugs


def load_version(vdir, where, errors):
    """Check required files; return parsed SPEC.toml or None."""
    for f in SPEC_REQUIRED:
        if not (vdir / f).is_file():
            errors.append(f"{where}: missing {f}")
    if not any(p.is_file() and p.suffix in CATALOG_SUFFIXES
               for p in vdir.glob("interfaces.*")):
        errors.append(f"{where}: missing interfaces.toml|yaml|yml|json")
    try:
        return load_toml(read(vdir / "SPEC.toml"))
    except (OSError, ValueError) as e:
        errors.append(f"{where}/SPEC.toml: cannot read ({e})")
        return None
