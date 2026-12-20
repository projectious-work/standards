# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The feature flag registry flags.toml of a repository."""
import datetime, json

from ..formats import load_toml, validate
from ..foundation import SETTINGS_SCHEMA, inside, read

FLAG_REGISTRY = "flags.toml"


def check_flags(repo, bundle, problems, warnings, today=None):
    """Validate the flag registry (ARC-039) and warn about overdue flags
    (ARC-041). The code that reads the flags is not checked."""
    path = repo / FLAG_REGISTRY
    if not (path.exists() or path.is_symlink()):
        return
    found, warned = [], []
    today = today or datetime.date.today()
    names = {}
    for flag in load_flags(repo, path, bundle, found):
        names[flag["name"]] = names.get(flag["name"], 0) + 1
        if names[flag["name"]] == 2:
            found.append(f"{flag['name']}: listed twice; fix: keep one entry per "
                         "flag (ARC-039)")
        check_flag(flag, today, found, warned)
    problems += [f"{FLAG_REGISTRY}: {f}" for f in found]
    warnings += [f"{FLAG_REGISTRY}: {w}" for w in warned]


def load_flags(repo, path, bundle, found):
    """The entries of a registry that fits the schema, else an empty list."""
    if not path.is_file():
        found.append("not a regular file; fix: replace it with a file, or remove "
                     "it (ARC-039)")
        return []
    if not inside(repo, path):
        found.append("resolves outside the repository; fix: replace the symlink "
                     "with a file (ARC-039)")
        return []
    try:
        data = load_toml(read(path))
    except ValueError as e:     # also text that is not UTF-8
        found.append(f"not valid TOML ({e}); fix: correct the syntax (ARC-039)")
        return []
    schema = json.loads(read(bundle / SETTINGS_SCHEMA))
    errors = []
    validate(data, schema["$defs"]["flag_registry"], schema, [], errors)
    found += [f"{a}: {c}; fix: {f} (ARC-039)" for a, c, f in errors]
    return [] if errors else data.get("flag", [])


def check_flag(flag, today, found, warned):
    name, kind = flag["name"], flag["kind"]
    if kind == "operational":
        if "default" not in flag:
            warned.append(f"{name}: operational flag without default; fix: state on "
                          "or off, whichever is safe when no value can be read "
                          "(ARC-079)")
    else:
        if "remove-by" not in flag:
            found.append(f"{name}: {kind} flag without remove-by; fix: add the date "
                         "by which the flag is removed (ARC-039)")
        if flag.get("default") == "on":
            found.append(f"{name}: {kind} flag with default on; fix: set default to "
                         "off and switch the flag on deliberately (ARC-079)")
    if "remove-by" in flag:
        days = (today - datetime.date.fromisoformat(flag["remove-by"])).days
        if days > 0:
            warned.append(f"{name}: {days} day(s) overdue, remove-by "
                          f"{flag['remove-by']}, owner {flag['owner']}; fix: remove "
                          "the flag and the code path it disables, or set a new date "
                          "in a reviewed change (ARC-041)")
