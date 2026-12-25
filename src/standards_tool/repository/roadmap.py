# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""roadmap.yaml: schema and references."""
import json

from ..formats import (
    YamlSubsetError, check_schema_keywords, load_toml, load_yaml, validate,
)
from ..foundation import OUTSIDE, ROADMAP, SPEC_REF, SPEC_ROOT, inside, read

ROADMAP_SCHEMA = "schemas/roadmap-v1.schema.json"


def roadmap_items(data):
    """[(group index, item index, item)] of a roadmap that passed the schema."""
    out = []
    for g, group in enumerate(data.get("groups") or []):
        for i, item in enumerate(group.get("items") or []):
            out.append((g, i, item))
    return out


def spec_status(repo, ref):
    """Status of docs/specs/<slug>/v<N>/SPEC.toml, None if absent, or
    "outside" if the path resolves outside the repository (not read)."""
    m = SPEC_REF.fullmatch(ref)
    path = repo / SPEC_ROOT / m.group(1) / f"v{m.group(2)}" / "SPEC.toml"
    if not inside(repo, path):
        return "outside"
    if not path.is_file():
        return None
    try:
        return load_toml(read(path)).get("status", "")
    except (OSError, ValueError):
        return ""


def check_roadmap(repo, bundle, problems, warnings):
    """Validate roadmap.yaml against the roadmap schema and the RMP-041
    reference rules. Return the item IDs, or None without a usable roadmap."""
    path, schema_path = repo / ROADMAP, bundle / ROADMAP_SCHEMA
    if not path.is_file():
        return None
    if not schema_path.is_file():
        problems.append(f"{schema_path}: missing; fix: reinstall the standards")
        return None
    if not inside(repo, path):
        problems.append(f"{ROADMAP}: {OUTSIDE}")
        return None
    try:
        data = load_yaml(read(path))
    except YamlSubsetError as e:
        warnings.append(f"{ROADMAP}: not validated, {e} is outside the YAML "
                        "subset standards.py reads without PyYAML; fix: "
                        "install PyYAML or simplify the file (RMP-041)")
        return None
    except ValueError as e:
        problems.append(f"{ROADMAP}: not valid YAML ({e}); fix: correct the "
                        "syntax")
        return None
    errors, schema = [], json.loads(read(schema_path))
    check_schema_keywords(schema)
    validate(data, schema, schema, [], errors)
    problems += [f"{ROADMAP}: {a}: {c}; fix: {f} (RMP-041)" for a, c, f in errors]
    if errors or not isinstance(data, dict):
        return None
    seen, groups = {}, {}
    for g, group in enumerate(data["groups"]):
        at = f"groups[{g}].id"
        if group["id"] in groups:
            problems.append(f"{ROADMAP}: {at}: {group['id']!r} is also "
                            f"{groups[group['id']]}; fix: use a unique ID "
                            "(RMP-041)")
        groups.setdefault(group["id"], at)
    items = roadmap_items(data)
    for g, i, item in items:
        at = f"groups[{g}].items[{i}]"
        if item["id"] in seen:
            problems.append(f"{ROADMAP}: {at}.id: {item['id']!r} is also "
                            f"{seen[item['id']]}; fix: give each item its own "
                            "ID, never reused (RMP-008, RMP-041)")
        seen.setdefault(item["id"], f"{at}.id")
    for g, i, item in items:
        at = f"groups[{g}].items[{i}]"
        for dep in item.get("dependencies", []):
            if dep not in seen:
                problems.append(f"{ROADMAP}: {at}.dependencies: {dep!r} is "
                                "not an item ID; fix: correct the reference "
                                "(RMP-014, RMP-041)")
        note = item.get("devNote")
        if note and not inside(repo, repo / note):
            problems.append(f"{ROADMAP}: {at}.devNote: {note} {OUTSIDE}")
        elif note and not (repo / note).is_file():
            problems.append(f"{ROADMAP}: {at}.devNote: {note} does not exist; "
                            "fix: add the note or correct the path (RMP-041)")
        for ref in item.get("specs", []):
            status = spec_status(repo, ref)
            if status == "outside":
                problems.append(f"{ROADMAP}: {at}.specs: {ref} {OUTSIDE}")
            elif status is None:
                problems.append(f"{ROADMAP}: {at}.specs: {ref} does not "
                                f"resolve to {SPEC_ROOT}/<slug>/v<N>; fix: "
                                "correct the reference (RMP-017)")
            elif status != "frozen" and item["status"] in (
                    "in_progress", "done", "released"):
                problems.append(f"{ROADMAP}: {at}.specs: {ref} is not frozen "
                                f"but the item is {item['status']}; fix: "
                                "freeze it first (RMP-017)")
    return set(seen)
