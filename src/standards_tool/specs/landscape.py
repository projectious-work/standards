# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The current specifications as a whole: references, overlaps, and size."""
import re

from ..foundation import line_of, read, split_code, strip_fences
from .versions import spec_files

REQUIREMENT = re.compile(r"[A-Z]{2,4}-[0-9]{3}")
DEFINITION = re.compile(rf"\*\*({REQUIREMENT.pattern})\*\*")
REFERENCE = re.compile(rf"(?<![\w-])({REQUIREMENT.pattern})(?![\w-])")
# The limits keep the search linear in a hostile text.
SPEC_LINK = re.compile(r"\]\(\s{0,9}<?([^)\s>]{1,1000}+)>?(?:\s{1,9}\"[^\"]{0,1000}+\")?\s{0,9}\)")
ITEM = re.compile(r"(\s*)(?:[-*+]|[0-9]{1,9}[.)])\s")
OVERLAP = 0.6           # shared word trigrams / trigrams of the shorter requirement
MIN_TRIGRAMS = 8        # shorter requirements are too similar by chance
MAX_REQUIREMENTS, MAX_WORDS, MAX_BASIS = 80, 8000, 3


def requirement_texts(text):
    """{ID: text} of the requirements defined in requirements.md. A requirement
    in a list ends with its item."""
    found, current, indent = {}, None, 0
    for line in strip_fences(text).splitlines():
        m = DEFINITION.search(line)
        if m:
            current = m.group(1)
            found.setdefault(current, line)
            item = ITEM.match(line)
            indent = len(item.group(1)) if item else -1
        elif line.startswith("#") or (
                (item := ITEM.match(line)) and len(item.group(1)) <= indent):
            current = None
        elif current:
            found[current] += " " + line
    return found


def trigrams(text):
    words = re.findall(r"[a-z0-9]+", DEFINITION.sub("", text).lower())
    return set(zip(words, words[1:], words[2:]))


def content(vdir, name):
    """The text of a file of a version, or '' when it cannot be read; other
    checks report a missing or broken file."""
    try:
        return read(vdir / name)
    except (OSError, ValueError):
        return ""


def broken_references(v, known, prefixes):
    """IDs of a specification prefix that no current version defines. The
    overview and CHANGES.md may name retired requirements."""
    for name in spec_files(v["dir"]):
        if name not in ("requirements.md", "journeys.md") and \
                not name.startswith("interfaces."):
            continue
        text, seen = content(v["dir"], name), set()
        for m in REFERENCE.finditer(text):
            ref = m.group(1)
            if ref in seen or ref in known or ref.split("-")[0] not in prefixes:
                continue
            seen.add(ref)
            yield (f"{v['where']}/{name}:{line_of(text, m.start())}: {ref} is not "
                   "defined in this version, its basis, or a current specification; "
                   "fix: name an existing requirement (SPL-047)")


def broken_links(root, v):
    for name in spec_files(v["dir"]):
        if not name.endswith(".md"):
            continue
        text, _ = split_code(strip_fences(content(v["dir"], name)))
        for m in SPEC_LINK.finditer(text):
            target = m.group(1).partition("#")[0]
            if not target or re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:|//", target):
                continue
            place = ((v["dir"] / name).parent / target).resolve()
            if not place.is_relative_to(root.resolve()) or not place.exists():
                yield (f"{v['where']}/{name}:{line_of(text, m.start())}: link "
                       f"{m.group(1)} points to nothing in the repository; fix: "
                       "correct the path (SPL-047)")


def overlaps(current, texts):
    """Pairs of requirements of two slugs with one ID or nearly one text."""
    items = [(v, rid, trigrams(text)) for v in current
             for rid, text in texts[v["slug"], v["n"]].items()]
    for i, (a, ra, ta) in enumerate(items):
        for b, rb, tb in items[i + 1:]:
            if a["slug"] == b["slug"]:
                continue
            if ra == rb:
                yield b, (f"{b['where']}: requirement {rb} is also defined in "
                          f"{a['where']}; fix: give each specification its own "
                          "prefix (SPL-048)")
            elif min(len(ta), len(tb)) >= MIN_TRIGRAMS and \
                    len(ta & tb) >= OVERLAP * min(len(ta), len(tb)):
                yield None, (f"{b['where']}: requirement {rb} repeats {ra} of "
                             f"{a['where']}; fix: keep one owner and cite it (SPL-048)")


def too_large(v, requirements):
    words = len(content(v["dir"], "requirements.md").split())
    basis = v["meta"].get("basis")
    for count, limit, what in (
            (len(requirements), MAX_REQUIREMENTS, "requirements"),
            (words, MAX_WORDS, "words in requirements.md"),
            (len(basis) if isinstance(basis, list) else 0, MAX_BASIS, "basis entries")):
        if count > limit:
            yield (f"{v['where']}: {count} {what}, limit {limit}; fix: split it, or "
                   "record at the next specification review why it stays whole "
                   "(SPL-049)")


def check_landscape(root, versions, errors, warnings):
    """Check the newest version of each slug. A finding that a draft can still
    repair is an error; a frozen version only gets a warning."""
    newest = {}
    for slug, n in versions:
        newest[slug] = max(n, newest.get(slug, 0))
    current = [versions[key] for key in sorted(newest.items())]
    texts = {key: requirement_texts(content(v["dir"], "requirements.md"))
             for key, v in versions.items()}
    prefixes = {rid.split("-")[0] for t in texts.values() for rid in t}
    everywhere = {rid for v in current for rid in texts[v["slug"], v["n"]]}

    def report(v, message):
        (errors if v and v["status"] == "draft" else warnings).append(message)

    for v in current:
        known, basis = set(everywhere), v["meta"].get("basis")
        for ref in basis if isinstance(basis, list) else []:
            slug, _, n = str(ref).partition("@v")
            known |= set(texts.get((slug, int(n) if n.isdecimal() else 0), ()))
        for message in (*broken_references(v, known, prefixes), *broken_links(root, v)):
            report(v, message)
        warnings.extend(too_large(v, texts[v["slug"], v["n"]]))
    for v, message in overlaps(current, texts):
        report(v, message)
