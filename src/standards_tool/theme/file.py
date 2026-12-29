# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The file of a theme: which one applies, and the files it names."""
import hashlib
from pathlib import PurePosixPath

from ..formats import load_toml
from ..foundation import SETTINGS, inside, read_inside
from .values import contrast_problems, value_problems

THEME = "theme.toml"
THEME_BYTES = 1000000
TYPEFACES, LOGOS = (".woff2",), (".svg", ".png")


def file_problem(base, path, types, place):
    """Why a file cannot be used, or None. No part of its path is a link."""
    pure = PurePosixPath(path)
    if pure.is_absolute() or ".." in pure.parts or "\\" in path or ":" in path or \
            not pure.parts:
        return f"{path} is outside {place}"
    try:
        if any(base.joinpath(*pure.parts[:i + 1]).is_symlink()
               for i in range(len(pure.parts))):
            return f"{path} is a link"
        size = (base / pure).stat().st_size if (base / pure).is_file() else None
    except (OSError, ValueError):
        size = None
    if pure.suffix not in types:
        return f"{path} is none of {', '.join('*' + t for t in types)}"
    if size is None:
        return f"{path} does not exist"
    return f"{path} has {size} bytes, limit {THEME_BYTES}" if size > THEME_BYTES else None


def named_theme(repo, errors):
    """The value of theme.file in standards.toml, or None; settings from which it cannot
    be read are an error, so that no page has the neutral look by mistake."""
    if not ((repo / SETTINGS).exists() or (repo / SETTINGS).is_symlink()):
        return None
    try:
        table = load_toml(read_inside(repo, repo / SETTINGS)).get("theme", {})
        path = table.get("file") if isinstance(table, dict) else 0
    except (OSError, ValueError):
        path = 0
    if path is None or (path and isinstance(path, str)):
        return path
    errors.append(f"{SETTINGS}: theme.file cannot be read; fix: correct the settings (UID-047)")
    return None


def theme_at(base, path, place, errors):
    """The theme in base/path with the bytes of its files; None with the
    problems in errors."""
    problem = file_problem(base, path, (".toml",), place)
    if problem:
        own = {f"{path} does not exist": "the file does not exist",
               f"{path} is outside {place}": f"the file is outside {place}"}
        errors.append(own.get(problem, problem))
        return None
    file = base / path
    raw, found = file.read_bytes(), []
    try:
        data = load_toml(raw.decode("utf-8"))
    except (ValueError, RecursionError):
        errors.append("not valid TOML")
        return None
    found += value_problems(data)
    if not found:
        found += contrast_problems(data["color"])
    digest, files = hashlib.sha256(raw), {}
    if not found:
        wanted = [(f["file"], TYPEFACES) for f in data.get("typeface", [])]
        wanted += [(f, LOGOS) for f in data.get("logo", {}).get("file", [])]
        for name, types in wanted:
            problem = file_problem(file.parent, name, types, "the directory of the theme")
            if problem:
                found.append(problem)
            else:
                files[name] = (file.parent / name).read_bytes()
                digest.update(files[name])
    errors += dict.fromkeys(found)
    return None if found else \
        {**data, "files": files, "path": path, "digest": digest.hexdigest()}


def neutral_theme(bundle, errors):
    """The theme of the bundle, or None; without the file no error."""
    if not (bundle / THEME).is_file():
        return None
    if bundle.is_symlink() and not inside(bundle.parent, bundle):   # git-graph.py
        errors.append("resolves outside the repository")
        return None
    return theme_at(bundle, THEME, "the bundle", errors)


def load_theme(repo, bundle, errors):
    """The theme that applies to a repository, or None. Each error is a whole
    finding; there is none when neither the repository nor the bundle has a theme."""
    unread, found = [], []
    path = named_theme(repo, unread)
    if unread:
        errors += unread
        return None
    theme = neutral_theme(bundle, found) if path is None else \
        theme_at(repo, path, "the repository", found)
    errors += [f"{path or f'{bundle.name}/{THEME}'}: {p}; fix: correct the theme (UID-047)"
               for p in found]
    return theme and {**theme, "path": path or f"{bundle.name}/{THEME}"}


def check_theme(repo, bundle, problems):
    """Report a theme of the repository that cannot be used."""
    if named_theme(repo, []) is not None:   # unreadable settings have their own check
        load_theme(repo, bundle, problems)
