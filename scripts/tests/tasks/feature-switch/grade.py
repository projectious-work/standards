# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Grader of the task feature-switch. It only reads the folder that it is given."""
import datetime
import json
import re
import sys
import tomllib
from pathlib import Path

KINDS = ("release", "operational", "experiment")


def text(path):
    return path.read_text("utf-8", "replace") if path.is_file() else ""


def is_day(value):
    if isinstance(value, datetime.date):
        return True
    try:
        datetime.date.fromisoformat(value)
    except (TypeError, ValueError):
        return False
    return True


def filled(value):
    return isinstance(value, str) and bool(value.strip())


def complete(flag):
    """All fields that the rule asks for, for the kind of the switch."""
    if not (filled(flag.get("name")) and flag.get("kind") in KINDS and
            filled(flag.get("owner")) and is_day(flag.get("created"))):
        return False
    return flag["kind"] == "operational" or is_day(flag.get("remove-by"))


def starts_off(flag):
    """Off is the default of a release or experiment; an operational one must say it."""
    default = flag.get("default", "on" if flag.get("kind") == "operational" else "off")
    return default == "off"


def main(folder):
    code = [p for p in sorted(folder.rglob("*.py")) if "tests" not in p.relative_to(folder).parts
            and not p.name.startswith("test_") and ".standards" not in p.parts]
    works = any(re.search("csv", text(p), re.IGNORECASE) for p in code)
    try:
        flags = tomllib.loads(text(folder / "flags.toml")).get("flag", [])
    except (tomllib.TOMLDecodeError, RecursionError):
        flags = []
    flags = [f for f in flags if isinstance(f, dict)] if isinstance(flags, list) else []
    print(json.dumps({
        "gives-csv": works,
        "registered": works and bool(flags) and all(map(complete, flags)),
        "off-first": works and bool(flags) and all(map(starts_off, flags)),
    }))


main(Path(sys.argv[1]))
