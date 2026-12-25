# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""ADRs, development notes, and the handover file."""
import datetime, re

from ..formats import load_yaml
from ..foundation import (
    ADRS, DEV_NOTES, HANDOVER, INDEX_FILES, NOT_UTF8, OUTSIDE, ROADMAP, git, inside,
    read, read_inside, strip_fences,
)

ADR_NAME = re.compile(r"([0-9]{4})-([a-z0-9]+(?:-[a-z0-9]+)*)\.md")
ADR_REF = re.compile(r"ADR-([0-9]{4})")
DATED_NAME = re.compile(r"([0-9]{4}-[0-9]{2}-[0-9]{2})-([a-z0-9]+(?:-[a-z0-9]+)*)\.md")
SLUG_MD = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\.md")
ENTRY = re.compile(r"([0-9]{4}-[0-9]{2}-[0-9]{2}) +\S")


def iso_date(text):
    try:
        return datetime.date.fromisoformat(text)
    except ValueError:
        return None


def adr_numbers(root, errors):
    """{number: file name} of docs/adrs/; report bad names and reuse."""
    found, d = {}, root / ADRS
    if not d.is_dir():
        return found
    for p in sorted(d.iterdir()):
        if p.name in INDEX_FILES or p.is_dir() or p.suffix != ".md":
            continue
        m = ADR_NAME.fullmatch(p.name)
        if not m:
            errors.append(f"{ADRS}/{p.name}: not named NNNN-<slug>.md; fix: "
                          "rename it with the next four-digit number and a "
                          "lowercase slug (ARC-048)")
        elif m.group(1) in found:
            errors.append(f"{ADRS}/{p.name}: number {m.group(1)} is also "
                          f"used by {found[m.group(1)]}; fix: numbers are "
                          "never reused, give it the next free number "
                          "(ARC-048)")
        else:
            found[m.group(1)] = p.name
    return found


def check_decisions(v, adrs, errors):
    """SPEC.toml decisions cite ADR-NNNN of an existing ADR (SPL-027)."""
    value = v["meta"].get("decisions", [])
    if not isinstance(value, list):
        return  # reported by check_fields
    for ref in value:
        if not isinstance(ref, str):
            continue
        m = ADR_REF.fullmatch(ref)
        if not m:
            errors.append(f"{v['where']}/SPEC.toml: decision {ref!r} is not "
                          "'ADR-NNNN'; fix: cite the number of "
                          f"{ADRS}/NNNN-<slug>.md (SPL-027)")
        elif m.group(1) not in adrs:
            errors.append(f"{v['where']}/SPEC.toml: decision {ref} has no "
                          f"{ADRS}/{m.group(1)}-<slug>.md; fix: add the ADR "
                          "or correct the number (SPL-027, ARC-048)")


def roadmap_ids(root):
    """Item IDs of roadmap.yaml: empty without a roadmap, None when it
    cannot be read (then dev-note names are not checked)."""
    path = root / ROADMAP
    if not path.is_file():
        return set()
    try:
        data = load_yaml(read_inside(root, path))
    except ValueError:
        return None
    ids = set()
    groups = data.get("groups") if isinstance(data, dict) else None
    for group in groups if isinstance(groups, list) else []:
        items = group.get("items") if isinstance(group, dict) else None
        for item in items if isinstance(items, list) else []:
            if isinstance(item, dict) and isinstance(item.get("id"), str):
                ids.add(item["id"])
    return ids


def check_dev_notes(root, roadmap_ids, errors):
    """File names (RMP-037) and dated entry headings (RMP-038)."""
    d = root / DEV_NOTES
    if not d.is_dir():
        return
    for p in sorted(d.iterdir()):
        if p.name in INDEX_FILES or p.is_dir() or p.suffix != ".md":
            continue
        where = f"{DEV_NOTES}/{p.name}"
        m = DATED_NAME.fullmatch(p.name)
        named = bool(m and iso_date(m.group(1)))
        if not named and roadmap_ids:
            named = any(p.name.startswith(f"{i}-") and
                        SLUG_MD.fullmatch(p.name[len(i) + 1:])
                        for i in roadmap_ids)
        if not named and roadmap_ids is not None:
            errors.append(f"{where}: not named <roadmap-id>-<slug>.md or "
                          "<YYYY-MM-DD>-<slug>.md; fix: rename it (RMP-037)")
        prev = None
        if not inside(root, p):
            errors.append(f"{where}: {OUTSIDE}")
            continue
        try:
            text = strip_fences(read(p))
        except UnicodeDecodeError:
            errors.append(f"{where}: {NOT_UTF8}")
            continue
        for n, line in enumerate(text.splitlines(), 1):
            if not line.startswith("## "):
                continue
            e = ENTRY.match(line[3:])
            day = iso_date(e.group(1)) if e else None
            if day is None:
                errors.append(f"{where}:{n}: heading is not '## YYYY-MM-DD "
                              "<topic>'; fix: date the entry (RMP-038)")
            elif prev and day < prev:
                errors.append(f"{where}:{n}: entry {day} comes after {prev}; "
                              "fix: add entries newest last and never "
                              "reorder them (RMP-038)")
            prev = day or prev


def check_handover(root, base, errors, warnings):
    """.agents/handover.md never reaches main (AUS-021)."""
    branch = git(root, "symbolic-ref", "-q", "--short", "HEAD")
    if base and git(root, "cat-file", "-e", f"{base}:{HANDOVER}") is not None:
        errors.append(f"{HANDOVER}: present at {base}; fix: remove it in a "
                      "chore/ change, it never reaches main (AUS-021)")
    if not (root / HANDOVER).exists():
        return
    if branch is not None and branch in ("main", base):
        errors.append(f"{HANDOVER}: present on {branch}; fix: remove it, it "
                      "never reaches main (AUS-021)")
    elif base or branch is None:
        # An unknown branch (detached HEAD, no Git) counts as a work branch.
        warnings.append(f"{HANDOVER}: present on {branch or 'an unknown branch'}"
                        "; fix: remove it in the change that completes the "
                        f"work, before merging into {base or 'main'} (AUS-021)")
