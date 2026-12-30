# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""How tests and checks look in each language: the data of the bundle and its lint."""
import json, re

from ..formats import load_toml, validate
from ..foundation import SETTINGS_SCHEMA, read, read_inside, shown

SAFEGUARD_DATA = "safeguards.toml"
LINE_KEYS = ("test", "attribute", "needed_attribute", "skip", "assertion", "suppression")
WILDCARDS = {"**": ".*", "*": "[^/]*", "?": "[^/]"}


def read_safeguard_data(bundle):
    """(data, errors) of the bundle; (None, []) without the file."""
    path = bundle / SAFEGUARD_DATA
    if not path.is_file():
        return None, []
    if not (bundle / SETTINGS_SCHEMA).is_file():
        return None, [("(top level)", f"{SETTINGS_SCHEMA} is missing", "reinstall the standards")]
    try:
        data = load_toml(read_inside(bundle, path))
    except ValueError as e:
        return None, [("(top level)", f"cannot be read ({e})", "correct the file")]
    errors, schema = [], json.loads(read(bundle / SETTINGS_SCHEMA))
    validate(data, schema["$defs"]["safeguards"], schema, [], errors)
    return data, errors or [*pattern_errors(data), *language_errors(data, schema)]


def pattern_errors(data):
    lines = [("suppression", data["suppression"])]
    lines += [(f"{row['id']}.{key}", row.get(key, [])) for row in data["language"]
              for key in LINE_KEYS]
    lines += [(f"shared.{row['files'][0]}", row["parts"]) for row in data["shared"]
              if row["form"] == "lines"]
    errors = []
    for at, patterns in lines:
        for pattern in patterns:
            try:
                names = re.compile(pattern).groupindex
            except (re.error, OverflowError, RecursionError) as e:
                errors.append((at, f"{shown(pattern)} is not valid ({e})", "correct it"))
                continue
            if at.endswith(".test") and "name" not in names:
                errors.append((at, f"{shown(pattern)} has no group name", "add (?P<name>...)"))
    return errors


def language_errors(data, schema):
    known = schema["properties"]["repository"]["properties"]["languages"]["items"]["enum"]
    ids = [row["id"] for row in data["language"]]
    return ([(name, "has no entry", "add [[language]] for it") for name in known if name not in ids]
            + [(shown(name), "is no language of the settings", "remove the entry")
               for name in ids if name not in known]
            + [(name, "listed twice", "keep one entry") for i, name in enumerate(ids)
               if name in ids[:i]])


def lint_safeguards(bundle):
    """Findings in the data; none for a bundle without it."""
    return [f"{SAFEGUARD_DATA}: {a}: {c}; fix: {f}" for a, c, f in read_safeguard_data(bundle)[1]]


def path_test(patterns):
    """A function that says whether a path fits one of the path patterns."""
    def expression(pattern):
        return "".join(WILDCARDS.get(p) or re.escape(p)
                       for p in re.split(r"(\*\*|\*|\?)", pattern))
    whole = [expression(p) for p in patterns if "/" in p]
    names = [expression(p) for p in patterns if "/" not in p]
    form = re.compile("|".join([f"(?:{p})" for p in whole] + [f"(?:.*/)?(?:{p})" for p in names]),
                      re.S)
    return lambda path: form.fullmatch(path) is not None


class Safeguards:
    """The data, ready for the comparison of files."""

    def __init__(self, data):
        self.is_test = path_test(data["tests"])
        self.is_settings = path_test([p for row in data["settings"] for p in row["files"]])
        self.anywhere = [re.compile(p) for p in data["suppression"]]
        self.languages = [(path_test(row["files"]), {
            "id": row["id"], **{key: [re.compile(p) for p in row.get(key, [])]
                                for key in LINE_KEYS}}) for row in data["language"]]
        self.shared = [(path_test(row["files"]), row) for row in data["shared"]]

    def languages_of(self, path):
        return [language for fits, language in self.languages if fits(path)]

    def shared_of(self, path):
        return next((row for fits, row in self.shared if fits(path)), None)


def load_safeguards(bundle):
    """The data of a bundle whose lint found nothing in it; None without the file."""
    data, errors = read_safeguard_data(bundle)
    if errors:
        raise ValueError(lint_safeguards(bundle)[0])
    return Safeguards(data) if data is not None else None
