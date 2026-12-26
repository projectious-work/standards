# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The views of a version: its diagrams and screen designs in SPEC.toml."""
from pathlib import PurePosixPath

from ..drawing import load_drawing
from ..foundation import digest
from .prototype import PROTOTYPE_BYTES, program_files, program_problems, program_texts
from .rulebook import KNOWN_PARTS, PART_KINDS, no_words, present_parts, reason_words
from .versions import version_files

DIAGRAMS = ("context", "container", "component", "flow", "sequence", "state",
            "deployment", "network", "data")
VIEW_FIELDS = {"kind": str, "none": str, "title": str, "file": str, "caption": str,
               "alt": str, "before": str, "before_alt": str, "alternative": bool,
               "style": str, "script": str, "still": str, "height": int}
PROTOTYPE_FIELDS = ("style", "script", "still", "height")
DRAWING_FILES = ("diagrams/*.toml",)
EARLIER_FILES = ("diagrams/*.mmd", "diagrams/*.dsl")   # of versions frozen before drawings
SCREEN_FILES = ("design/*.svg", "design/*.png", "design/*.jpg", "design/*.webp",
                "design/*.txt")
PICTURE_FILES = SCREEN_FILES[:4]
VIEW_BYTES = 1000000


def view_entries(meta):
    """The [[view]] tables of SPEC.toml."""
    entries = meta.get("view", [])
    return [e for e in entries if isinstance(e, dict)] \
        if isinstance(entries, list) else []


def image_path(entry):
    """The path of the picture of a view, or None: a drawing, an earlier diagram
    without an image, and a text capture have none."""
    path = entry.get({"screen": "file", "prototype": "still"}.get(entry.get("kind"), "image"))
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
    screen = entry.get("kind") in ("screen", "prototype")
    problem = path_problem(vdir, image_path(entry),
                           PICTURE_FILES if screen else ("diagrams/*.svg",))
    if problem or screen:
        return problem
    file = entry.get("file")
    if not isinstance(file, str) or path_problem(vdir, file, EARLIER_FILES):
        return "the source is missing"
    expected = digest(vdir / file)
    return None if entry.get("source_sha256") == expected else \
        f"source_sha256 is not the digest of {file}, expected {expected}"


def field_problems(entry):
    kind, none = entry.get("kind"), "none" in entry
    for field, value in entry.items():
        if field not in VIEW_FIELDS:
            yield f"unknown field '{field}'"
        elif type(value) is not VIEW_FIELDS[field] or \
                field == "height" and not 200 <= value <= 900:
            yield f"field '{field}' has the wrong type"
        elif none and field not in ("kind", "none") or \
                field in ("before", "before_alt") and kind != "screen" or \
                field in PROTOTYPE_FIELDS and kind != "prototype" or \
                field == "alternative" and kind == "prototype":
            yield f"field '{field}' is not allowed here"
    needed = ["kind", *(["none"] if none else ["title", "file", "caption", "alt"])]
    needed += ["script", "still"] if kind == "prototype" and not none else []
    needed += [b for a, b in (("before", "before_alt"), ("before_alt", "before"))
               if a in entry and not none]
    for field in needed:
        if field not in entry or isinstance(entry[field], str) and \
                not entry[field].strip():
            yield f"field '{field}' is missing"
    if isinstance(kind, str) and kind.strip() and kind not in (*DIAGRAMS, "screen", "prototype"):
        yield f"unknown kind '{kind}'"


def check_views(v, book, errors):
    """Report entries that break the format, kinds that are missing, and
    drawings that cannot be drawn."""
    where, entries = f"{v['where']}/SPEC.toml", view_entries(v["meta"])
    for n, entry in enumerate(entries, 1):
        title = entry.get("title")
        name = title if isinstance(title, str) and title.strip() else n
        problems = list(field_problems(entry))
        if not problems and "none" not in entry:
            screen, prototype = entry["kind"] == "screen", entry["kind"] == "prototype"
            files = program_files(entry) if prototype else \
                [(entry["file"], SCREEN_FILES if screen else DRAWING_FILES)]
            files += [(entry[f], PICTURE_FILES) for f in ("before", "still") if f in entry]
            problems = [p for file, types in files
                        if (p := path_problem(v["dir"], file, types))]
            if not problems and prototype:
                size = sum((v["dir"] / f).stat().st_size for f, _ in program_files(entry))
                if size > PROTOTYPE_BYTES:
                    problems = [f"the prototype has {size} bytes, limit {PROTOTYPE_BYTES}"]
                else:
                    errors += [f"{v['where']}/{file}: {p}; fix: put styles and the program "
                               "into the files of the view (SPL-070)"
                               for file, p in program_problems(program_texts(v["dir"], entry))]
            elif not problems and not screen:
                found = []
                load_drawing(v["dir"] / entry["file"], entry["kind"], found)
                errors += [f"{v['where']}/{entry['file']}: {p}; fix: correct the drawing, or "
                           "split it into two (SPL-068)" for p in found]
        errors += [f"{where}: view '{name}': {p}; fix: correct the entry or the "
                   "file (SPL-063)" for p in problems]
    errors += [f"{where}: {p}; fix: correct the view or the answer (SPL-062)"
               for p in kind_problems(v, book, entries)]


def kind_problems(v, book, entries):
    why = present_parts(book, v["meta"])
    parts = {kind: part for part, kind in PART_KINDS.items()}
    for kind in (*DIAGRAMS, "screen", "prototype"):
        of_kind, part = [e for e in entries if e.get("kind") == kind], parts.get(kind)
        none = sum("none" in e for e in of_kind)
        views = [e for e in of_kind if "none" not in e]
        chosen = [e for e in views if e.get("alternative") is not True]
        reason, asked = why.get(part), KNOWN_PARTS[part][1] if part else ""
        if none and views:
            yield f"kind {kind} has a none entry and a view"
        elif none > 1:
            yield f"kind {kind} has a none entry and a second one"
        elif part and reason is None and views:
            yield (f"a view of kind {kind} is there, but question '{asked}' is "
                   f"{no_words(v['meta'], asked)}")
        elif none and reason and reason[0] == "question":
            yield f"kind {kind} has a none entry and a yes to '{reason[1]}'"
        elif none and not reason and kind != "screen":
            yield f"kind {kind} allows no none entry"
        elif kind == "prototype" and len(views) > 1:
            yield f"{len(views)} views of kind prototype, one is allowed"
        elif reason and not none and not chosen:
            yield f"no view of kind {kind}, because {reason_words(reason)}"
        elif kind == "screen" and v["kind"] == "feature" and not none and not chosen:
            yield "no view of kind screen, because a feature needs it or a reason"
