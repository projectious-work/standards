# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Settings with a default in the bundle: their list, layers, and policy."""
import datetime, json

from ..formats import load_toml, validate
from ..foundation import SETTINGS, SETTINGS_SCHEMA, read, read_inside

SETTING_DATA = "settings.toml"
COMPANY = "company default"


def load_setting_list(bundle):
    """The entries of the bundle's list; none when the bundle has no file, or
    one that lint_setting_data rejects."""
    data, errors = read_setting_list(bundle)
    return [] if errors else data["setting"]


def read_setting_list(bundle):
    """(data, schema errors) of the bundle's list."""
    path = bundle / SETTING_DATA
    if not path.is_file():
        return {"setting": []}, []
    try:
        data = load_toml(read(path))
    except ValueError as e:
        return None, [("(top level)", f"not valid TOML ({e})", "correct the syntax")]
    errors, schema = [], json.loads(read(bundle / SETTINGS_SCHEMA))
    validate(data, schema["$defs"]["setting_list"], schema, [], errors)
    return data, errors


def lookup(data, key):
    """The value at a dotted key, or None."""
    for part in key.split("."):
        if not isinstance(data, dict) or part not in data:
            return None
        data = data[part]
    return data


def weaker(entry, value, limit):
    return value > limit if entry["stricter"] == "lower" else value < limit


def exception_expiry(entry, data, today):
    """The last expiry date of an exception to the rule of the setting, or
    None. Without a date for today an expired one counts too, so that generated
    text does not depend on the clock."""
    dates = [e["expires"] for e in data.get("repository", {}).get("exceptions", [])
             if e["rule"] == entry["rule"]]
    last = max(dates, default=None)
    expired = last and today and datetime.date.fromisoformat(last) < today
    return None if expired else last


def default_of(entry, data):
    """(default, origin): the strictest default of the declared profiles and
    overlays, else the company default."""
    repository, own = data.get("repository", {}), entry.get("profiles", {})
    found = [(own[p], f"profile {p}") for p in
             repository.get("profiles", []) + repository.get("overlays", []) if p in own]
    if not found:
        return entry["default"], COMPANY
    best = found[0]
    for other in found[1:]:
        if "stricter" in entry and weaker(entry, best[0], other[0]):
            best = other
    return best


def resolve(entry, data, today):
    """(value in force, origin, finding or None) of one setting. `data` is a
    standards.toml that fits the schema."""
    default, origin = default_of(entry, data)
    value = lookup(data, entry["key"])
    if value is None:
        return default, origin, None
    if entry["policy"] == "stricter-only" and weaker(entry, value, default):
        if not exception_expiry(entry, data, today):
            bound = "most" if entry["stricter"] == "lower" else "least"
            return default, origin, (
                entry["key"], f"{value} is weaker than the {origin} {default}",
                f"use at {bound} {default}, or add a reviewed exception to "
                f"{entry['rule']} (PRF-040)")
        return value, f"{SETTINGS}, exception to {entry['rule']}", None
    return value, SETTINGS, None


def writing_language(repo):
    """The language of the texts for people: writing.language of standards.toml,
    else the company default."""
    path = repo / SETTINGS
    try:
        value = lookup(load_toml(read_inside(repo, path)), "writing.language") \
            if path.is_file() else None
    except ValueError:
        value = None
    return value if isinstance(value, str) and value else "en"


def policy_findings(bundle, data, today):
    """(key path, cause, fix) of each value that is weaker than allowed."""
    found = [resolve(e, data, today)[2] for e in load_setting_list(bundle)]
    return [f for f in found if f]


def setting_notes(repo, bundle):
    """{standard: sentence} for the generated views: the numbers in force that
    differ from the company default. None for a file that breaks the schema."""
    path = repo / SETTINGS
    try:
        data = load_toml(read_inside(repo, path)) if path.is_file() else {}
    except ValueError:
        return {}
    if settings_schema_errors(bundle, data):
        return {}
    notes = {}
    for entry in load_setting_list(bundle):
        value, origin, _ = resolve(entry, data, None)
        if isinstance(value, int) and value != entry["default"]:
            until = ""
            if "exception" in origin:
                until = (f", exception until {exception_expiry(entry, data, None)}, "
                         f"then {default_of(entry, data)[0]}")
            notes.setdefault(entry["standard"], []).append(
                f"`{entry['key']}` = {value} (`{entry['rule']}`{until})")
    return {f: "Values in force in this repository: " + ", ".join(n) + "."
            for f, n in notes.items()}


def settings_schema_errors(bundle, data):
    """(key path, cause, fix) of each violation of the settings schema."""
    errors, schema = [], json.loads(read(bundle / SETTINGS_SCHEMA))
    validate(data, schema, schema, [], errors)
    return errors


def lint_setting_data(bundle, defined, shown_standards):
    """Findings in the bundle's list of settings."""
    data, errors = read_setting_list(bundle)
    if not errors:
        schema = json.loads(read(bundle / SETTINGS_SCHEMA))
        keys = [e["key"] for e in data["setting"]]
        for i, entry in enumerate(data["setting"]):
            lint_setting(bundle, schema, defined, shown_standards, entry, errors)
            if entry["key"] in keys[:i]:
                errors.append((entry["key"], "listed twice", "keep one entry"))
    return list_findings(errors)


def list_findings(errors):
    return [f"{SETTING_DATA}: {a}: {c}; fix: {f}" for a, c, f in errors]


def lint_setting(bundle, schema, defined, shown_standards, entry, errors):
    key, found = entry["key"], schema
    for part in key.split("."):
        found = found.get("properties", {}).get(part, {})
    if not found:
        errors.append((key, f"not a key of {SETTINGS_SCHEMA}", "add it there"))
        return
    own = entry.get("profiles", {})
    for value in (entry["default"], *own.values()):
        validate(value, found, schema, [key], errors)
    if "default" in found and found["default"] != entry["default"]:
        errors.append((key, f"default {entry['default']!r} differs from "
                       f"{found['default']!r} in {SETTINGS_SCHEMA}", "use one default"))
    standard = entry["standard"]
    if entry["rule"] not in defined or standard not in shown_standards \
            or f"**{entry['rule']}**" not in read(bundle / standard):
        errors.append((key, f"{entry['rule']} is not a rule of {standard} in a skill "
                       "or the always-on block", "name the standard that owns the rule"))
    repository = schema["properties"]["repository"]["properties"]
    known = [n for k in ("profiles", "overlays") for n in repository[k]["items"]["enum"]]
    errors += [(key, f"unknown profile {p}", "use a profile or overlay of the schema")
               for p in own if p not in known]
    if "stricter" in entry:
        if not all(isinstance(v, int) for v in (entry["default"], *own.values())):
            errors.append((key, "stricter needs whole numbers", "remove stricter"))
    elif entry["policy"] == "stricter-only" or len(set(own.values())) > 1:
        errors.append((key, "no order for a stricter-only setting or for profiles "
                       "that differ", "add stricter"))
