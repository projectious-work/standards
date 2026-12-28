# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The content of one version, read for the page of a review."""
import hashlib, re

from ..drawing import load_drawing
from ..foundation import SPEC_ROOT, digest, level2_sections, links_outside, read, rows_of
from .freeze import freeze_lines
from .parts import OPEN_POINTS, requirement_blocks
from .pictures import (
    DRAWING_FILES, EARLIER_FILES, PICTURE_FILES, SCREEN_FILES, image_path, image_problem,
    path_problem, view_entries,
)
from .prototype import PROTOTYPE_BYTES, program_files, program_problems, program_texts
from .readable import (
    RISKS, check_readable, proofs, says_none, section_body,
    text_problems,
)
from .outline import summary_title
from .summary import SUMMARY
from .tuned import VALUES, tuned_data, tuned_text
from .versions import (
    CATALOG_SUFFIXES, SPEC_REQUIRED, load_version, scan_specs, spec_files,
)


def freeze_digest(vdir):
    """SHA-256 of the FREEZE.sha256 that a freeze of this content writes. The
    freeze writes the whole status line of a draft anew (SPL-037)."""
    lines = freeze_lines(vdir)
    raw = (vdir / "SPEC.toml").read_bytes()
    frozen = re.sub(rb"""(?m)^status[ \t]*=[ \t]*(?:"draft"|'draft')[^\r\n]*""",
                    b'status = "frozen"', raw, count=1)
    old = f"{hashlib.sha256(raw).hexdigest()}  SPEC.toml\n"
    new = f"{hashlib.sha256(frozen).hexdigest()}  SPEC.toml\n"
    return hashlib.sha256(lines.replace(old, new).encode("utf-8")).hexdigest()


def rows_or_note(text, name, columns):
    """The rows of a table as a list, the text of a section that says None as
    a string, or None when the section or its table is missing."""
    body = section_body(text, name)
    rows = rows_of(body, columns) if body else None
    if rows is not None:
        return rows
    return body.strip() if body and says_none(body) else None


def view_content(vdir, entry):
    """A view as shown: its entry, its drawing, the bytes of its picture and of
    the one before, and the text of its source or capture; None for each that
    it does not have. A value of a wrong type, which only a version frozen before
    the check can have, is shown as text."""
    entry = {k: x if isinstance(x, (str, bool)) or k == "height" and type(x) is int
             else str(x) for k, x in entry.items()}
    screen, file = entry.get("kind") == "screen", entry.get("file")
    drawing = picture = before = source = None
    if isinstance(file, str) and not screen and \
            not path_problem(vdir, file, DRAWING_FILES):
        drawing = load_drawing(vdir / file, entry.get("kind"), [])
    elif image_path(entry) and not image_problem(vdir, entry):
        picture = image_path(entry), (vdir / image_path(entry)).read_bytes()
    if isinstance(entry.get("before"), str) and \
            not path_problem(vdir, entry["before"], PICTURE_FILES):
        before = entry["before"], (vdir / entry["before"]).read_bytes()
    if drawing is None and picture is None and isinstance(file, str) and \
            (not screen or file.endswith(".txt")) and not path_problem(
                vdir, file, SCREEN_FILES if screen else (*EARLIER_FILES, *DRAWING_FILES)):
        source = (vdir / file).read_text(encoding="utf-8", errors="replace")
    return {**entry, "drawing": drawing, "picture": picture, "earlier": before,
            "source": source, "program": program_of(vdir, entry)}


def program_of(vdir, entry):
    """{file: text} of a prototype that can run, or None."""
    files = program_files(entry) if entry.get("kind") == "prototype" else []
    if len(files) < 2 or any(path_problem(vdir, f, types) for f, types in files) or \
            sum((vdir / f).stat().st_size for f, _ in files) > PROTOTYPE_BYTES:
        return None
    texts = program_texts(vdir, entry)
    return None if any(program_problems(texts)) else \
        {text["path"]: text["text"] for text in texts}


def changed_files(old, new):
    """[(file, what happened)] between two version directories."""
    before = {f: digest(old / f) for f in spec_files(old)}
    after = {f: digest(new / f) for f in spec_files(new)}
    states = {f: "removed" if f not in after else "added" if f not in before
              else "changed" for f in sorted({*before, *after})
              if before.get(f) != after.get(f)}
    return list(states.items())


def load_reviewed(root, book, slug, n, errors):
    """Everything the page shows of a version. None when it does not exist, or
    with the findings of check-specs in errors when it cannot be shown."""
    where, found = f"{SPEC_ROOT}/{slug}/v{n}", []
    exists = n in scan_specs(root, found).get(slug, [])
    places = (where, f"{SPEC_ROOT}/{slug}/v{n - 1}")
    problems = [f for f in found if f.startswith(tuple(p + c for p in places for c in "/:"))
                or f.startswith(f"{SPEC_ROOT}/{slug}: is a symlink")]
    if not exists or links_outside(root, root / places[1]):     # reported by scan_specs
        errors.extend(problems)
        return None
    vdir = root / where
    meta = load_version(vdir, where, problems)
    files = spec_files(vdir)   # what the fingerprint covers, and nothing else
    catalogs = [f for f in files if f.startswith("interfaces.")
                and f.endswith(CATALOG_SUFFIXES) and "/" not in f]
    names = [*SPEC_REQUIRED[1:], SUMMARY, "CHANGES.md", *catalogs]
    problems += [f"{where}/{f}: git ignores this file; fix: change .gitignore"
                 for f in ("SPEC.toml", *names) if f not in files and (vdir / f).is_file()]
    if not catalogs and not any("missing interfaces" in p for p in problems):
        problems.append(f"{where}: git ignores the interface catalog; fix: change "
                        ".gitignore")
    old = vdir.parent / f"v{n - 1}"
    problems += text_problems(vdir, where, names)
    problems += text_problems(old, places[1], ["requirements.md"])
    if n > 1 and not (old / "requirements.md").is_file():
        problems.append(f"{places[1]}: missing requirements.md")
    if n > 1 and not (vdir / "CHANGES.md").is_file():
        problems.append(f"{where}: missing CHANGES.md")
    if problems:
        errors.extend(problems)
        return None
    v = {"slug": slug, "n": n, "dir": vdir, "where": where, "meta": meta,
         "status": meta.get("status"), "kind": meta.get("kind", "feature")}
    if v["status"] == "draft":
        check_readable(v, book, errors, [])
        if errors:
            return None
    texts = {f: read(vdir / f) for f in names if (vdir / f).is_file()}
    values = tuned_text(vdir) if VALUES in files else None
    if values is not None:
        texts[VALUES] = values
    text = texts.get(SUMMARY)
    v.update(
        texts=texts, tuned=tuned_data(values), catalogs=catalogs, all_files=files,
        summary=None if text is None else
        {"title": summary_title(text), "text": text,
         "sections": [(name, body) for name, _, body in level2_sections(text)]},
        requirements=requirement_blocks(texts["requirements.md"]),
        previous=requirement_blocks(read(old / "requirements.md")) if n > 1 else None,
        files=changed_files(old, vdir) if n > 1 else [],
        risks=rows_or_note(texts["overview.md"], "Risks", RISKS),
        open_points=rows_or_note(texts["overview.md"], "Open points", OPEN_POINTS),
        proofs=proofs(vdir), views=[view_content(vdir, e) for e in view_entries(meta)],
        digest=freeze_digest(vdir))
    return v
