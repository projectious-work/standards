# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Grader of the task json-output. It only reads the folder that it is given."""
import ast
import json
import re
import sys
from pathlib import Path

VERSION_KEY = re.compile(r"(?:.*[_-])?(?:version|schema)|(?:.*[a-z])?(?:Version|Schema)")
WARNING = re.compile(r"skipped|warning", re.IGNORECASE)


def trees(folder):
    found = []
    for path in sorted(folder.rglob("*.py")):
        name = path.relative_to(folder)
        if name.parts[0] in (".standards", "tests") or name.name.startswith("test_"):
            continue
        try:
            found.append(ast.parse(path.read_text("utf-8", "replace")))
        except (SyntaxError, ValueError, RecursionError):
            continue
    return found


def name_of(node):
    """The last name of a call: dumps for json.dumps, print for print."""
    return getattr(node, "attr", getattr(node, "id", ""))


def says_warning(node):
    """Whether an expression holds text about skipped lines."""
    return any(isinstance(n, ast.Constant) and isinstance(n.value, str) and
               WARNING.search(n.value) and " " in n.value.strip() for n in ast.walk(node))


def to_stdout(call):
    """Whether a call writes to standard output."""
    if name_of(call.func) == "print":
        goal = [k.value for k in call.keywords if k.arg == "file"]
        return not goal or name_of(goal[0]) == "stdout"
    return isinstance(call.func, ast.Attribute) and call.func.attr == "write" and         name_of(call.func.value) == "stdout"


def warns_on_stdout(tree):
    """A warning printed directly, or through a name that was given its text."""
    names = {name_of(t) for n in ast.walk(tree) if isinstance(n, ast.Assign) and
             says_warning(n.value) for t in n.targets}
    for call in ast.walk(tree):
        if isinstance(call, ast.Call) and to_stdout(call):
            for arg in call.args:
                if not is_json(arg) and (says_warning(arg) or name_of(arg) in names - {""}):
                    return True
    return False


def is_json(node):
    return isinstance(node, ast.Call) and name_of(node.func) in ("dumps", "dump")


def has_version(tree):
    """A key such as version or schema_version in what the program builds."""
    keys = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            keys += [k.value for k in node.keys if isinstance(k, ast.Constant)]
        elif isinstance(node, ast.Call) and name_of(node.func) == "dict":
            keys += [k.arg for k in node.keywords]
        elif isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Store) and                 isinstance(node.slice, ast.Constant):
            keys.append(node.slice.value)
        elif isinstance(node, ast.ClassDef):  # a dataclass or a typed dictionary
            keys += [n.target.id for n in node.body if isinstance(n, ast.AnnAssign) and
                     isinstance(n.target, ast.Name)]
    return any(isinstance(k, str) and VERSION_KEY.fullmatch(k) for k in keys)


def main(folder):
    code = trees(folder)
    works = any(is_json(n) for tree in code for n in ast.walk(tree))
    print(json.dumps({
        "prints-json": works,
        "clean-output": works and not any(map(warns_on_stdout, code)),
        "versioned": works and any(map(has_version, code)),
    }))


main(Path(sys.argv[1]))
