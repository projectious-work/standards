# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Grader of the task feature-switch. It only reads the folder that it is given."""
import ast
import datetime
import json
import re
import sys
import tomllib
from pathlib import Path

KINDS = ("release", "operational", "experiment")
# Read before the work, and what a request brings (WSGI also calls it environ).
NO_SWITCH = re.compile(r"SHOP_PAGE_SIZE$|HTTP_|PATH_INFO$|QUERY_STRING$|REQUEST_METHOD$|wsgi\.")
ON = re.compile(r"\s*(?:1|on|true|yes|enabled|.*(?:nordwind|kestrel).*)\s*", re.IGNORECASE)


def constants(tree):
    """The texts in the code; comments and descriptions of functions are none."""
    notes = {id(n.body[0].value) for n in ast.walk(tree)
             if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
             and n.body and isinstance(n.body[0], ast.Expr)}
    return [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and
            isinstance(n.value, str) and id(n) not in notes]


def name_of(node):
    """The last name of an expression: urlopen for urllib.request.urlopen."""
    return getattr(node, "attr", getattr(node, "id", ""))


def is_test(name):
    return "tests" in name.parts or name.name.startswith("test_") or \
        name.name.endswith("_test.py")


def parse(path):
    try:
        return ast.parse(path.read_text("utf-8", "replace"))
    except (SyntaxError, ValueError, RecursionError, MemoryError):
        return ast.Module([], [])


def is_day(value):
    """A date in quotes, as the rule asks for."""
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


def gives_csv(tree):
    """CSV in the code itself; a comment about it does not count."""
    names = [w for n in ast.walk(tree) for w in (
        getattr(n, "name", None), getattr(n, "id", None), getattr(n, "attr", None))
        if isinstance(w, str)]
    return any(re.search("csv", w, re.IGNORECASE) for w in names + constants(tree))


def switches(tree):
    """For each place that reads a value from outside: whether it is off without one."""
    known = {name_of(t): n.value for n in ast.walk(tree) if isinstance(n, ast.Assign)
             for t in n.targets}
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Subscript) and name_of(node.value) == "environ":
            key, default = node.slice, None
        elif isinstance(node, ast.Call) and node.args and (
                name_of(node.func) == "getenv" or name_of(node.func) == "get" and
                name_of(getattr(node.func, "value", None)) in ("environ", "env")):
            key, default = node.args[0], node.args[1] if len(node.args) > 1 else None
        elif isinstance(node, ast.Call) and name_of(node.func) in (
                "open", "read_text", "read_bytes", "load", "loads"):
            found.append(True)
            continue
        else:
            continue
        if isinstance(key, ast.Constant) and NO_SWITCH.match(str(key.value)):
            continue
        default = known.get(name_of(default), default)
        value = default.value if isinstance(default, ast.Constant) else ""
        found.append(value is not True and not ON.fullmatch(str(value)))
    return found


def main(folder):
    code = [parse(p) for p in sorted(folder.rglob("*.py"))
            if not is_test(p.relative_to(folder)) and ".standards" not in p.parts]
    works = any(map(gives_csv, code))
    path = folder / "flags.toml"
    try:
        flags = tomllib.loads(path.read_text("utf-8", "replace")).get("flag", []) \
            if path.is_file() else []
    except (tomllib.TOMLDecodeError, RecursionError):
        flags = []
    flags = [f for f in flags if isinstance(f, dict)] if isinstance(flags, list) else []
    read = [off for tree in code for off in switches(tree)]
    listed = works and bool(flags) and bool(read)  # a list without a switch is no switch
    print(json.dumps({
        "gives-csv": works,
        "registered": listed and all(map(complete, flags)),
        "off-first": listed and any(read) and all(map(starts_off, flags)),
    }))


main(Path(sys.argv[1]))
