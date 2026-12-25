# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The views of a version: its diagrams and screen designs in SPEC.toml."""
from pathlib import PurePosixPath

from ..foundation import digest
from .versions import version_files

DIAGRAMS = ("context", "container", "component", "flow", "sequence", "state",
            "deployment", "network", "data")
REQUIRED_VIEWS = {
    "concept": ("context", "flow"),
    "architecture": ("context", "container", "sequence", "deployment", "network",
                     "data"),
    "feature": ("flow", "network", "data", "screen")}
VIEW_FIELDS = {"kind": str, "none": str, "title": str, "file": str, "alt": str,
               "image": str, "source_sha256": str, "alternative": bool}
DIAGRAM_FILES = ("diagrams/*.mmd", "diagrams/*.dsl")
SCREEN_FILES = ("design/*.svg", "design/*.png", "design/*.jpg", "design/*.webp",
                "design/*.txt")
VIEW_BYTES = 1000000


def view_entries(meta):
    """The [[view]] tables of SPEC.toml."""
    entries = meta.get("view", [])
    return [e for e in entries if isinstance(e, dict)] \
        if isinstance(entries, list) else []


def image_path(entry):
    """The path of the picture of a view, or None: a diagram without an
    image and a text capture have none."""
    path = entry.get("file" if entry.get("kind") == "screen" else "image")
    return path if isinstance(path, str) and not path.endswith(".txt") else None


def path_problem(vdir, path, types):
    """Why a file of a view cannot be used, or None."""
    pure = PurePosixPath(path)
    if pure.is_absolute() or ".." in pure.parts or "\\" in path or ":" in path:
        return f"{path} is outside the version"
    here, link = vdir / pure, False
    try:
        link = any(vdir.joinpath(*pure.parts[:i + 1]).is_symlink()
                   for i in range(len(pure.parts)))
        # A file that git ignores would not reach the reader of the repository.
        size = here.stat().st_size if here.is_file() and \
            pure.as_posix() in version_files(vdir) else None
    except (OSError, ValueError):
        size = None
    if link:
        return f"{path} is a link"
    if not any(pure.parts[:1] == PurePosixPath(t).parts[:1]
               and pure.suffix == PurePosixPath(t).suffix for t in types):
        return f"{path} is none of {', '.join(types)}"
    if size is None:
        return f"{path} does not exist"
    return f"{path} has {size} bytes, limit {VIEW_BYTES}" if size > VIEW_BYTES else None


def image_problem(vdir, entry):
    """Why the picture of a view cannot be shown, or None."""
    screen = entry.get("kind") == "screen"
    problem = path_problem(vdir, image_path(entry),
                           SCREEN_FILES if screen else ("diagrams/*.svg",))
    if problem or screen:
        return problem
    file = entry.get("file")
    if not isinstance(file, str) or path_problem(vdir, file, DIAGRAM_FILES):
        return "the source is missing"
    expected = digest(vdir / file)
    return None if entry.get("source_sha256") == expected else \
        f"source_sha256 is not the digest of {file}, expected {expected}"


def field_problems(entry):
    kind, none = entry.get("kind"), "none" in entry
    for field, value in entry.items():
        if field not in VIEW_FIELDS:
            yield f"unknown field '{field}'"
        elif type(value) is not VIEW_FIELDS[field]:
            yield f"field '{field}' has the wrong type"
        elif none and field not in ("kind", "none") or \
                field == "image" and kind == "screen" or \
                field == "source_sha256" and "image" not in entry:
            yield f"field '{field}' is not allowed here"
    needed = ["kind", *(["none"] if none else ["title", "file", "alt"])]
    if "image" in entry and not none:
        needed.append("source_sha256")
    for field in needed:
        if field not in entry or isinstance(entry[field], str) and \
                not entry[field].strip():
            yield f"field '{field}' is missing"
    if isinstance(kind, str) and kind.strip() and kind not in (*DIAGRAMS, "screen"):
        yield f"unknown kind '{kind}'"


def check_views(v, errors, warnings):
    """Report entries that break the format, and missing kinds."""
    where, entries = f"{v['where']}/SPEC.toml", view_entries(v["meta"])
    for n, entry in enumerate(entries, 1):
        title = entry.get("title")
        name = title if isinstance(title, str) and title.strip() else n
        problems = list(field_problems(entry))
        if not problems and "none" not in entry:
            screen = entry["kind"] == "screen"
            problem = path_problem(v["dir"], entry["file"],
                                   SCREEN_FILES if screen else DIAGRAM_FILES)
            if not problem and "image" in entry:
                problem = image_problem(v["dir"], entry)
            problems = [problem] if problem else []
            if not screen and "image" not in entry:
                warnings.append(f"{where}: view '{name}' has no image; fix: draw it "
                                "as SVG and add image and source_sha256")
        errors.extend(f"{where}: view '{name}': {p}; fix: correct the entry or the "
                      "file (SPL-063)" for p in problems)
    fix = "fix: list a view, or one entry with none and the reason (SPL-062)"
    for kind in (*DIAGRAMS, "screen"):
        of_kind = [e for e in entries if e.get("kind") == kind]
        none = sum("none" in e for e in of_kind)
        shown_views = [e for e in of_kind if "none" not in e]
        if none and shown_views:
            errors.append(f"{where}: {kind} has views and a none entry; {fix}")
        elif none > 1:
            errors.append(f"{where}: {kind} has two none entries; {fix}")
        elif not none and kind in REQUIRED_VIEWS.get(str(v["kind"]), ()) and \
                all(e.get("alternative") is True for e in shown_views):
            errors.append(f"{where}: no view of kind {kind}; {fix}")
