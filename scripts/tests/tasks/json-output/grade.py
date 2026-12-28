# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Grader of the task json-output. It only reads the folder that it is given."""
import ast
import json
import re
import sys
from pathlib import Path

VERSION_KEY = re.compile(r"(?:.*[_-])?(?:version|schema)|(?:.*[a-z])?(?:Version|Schema)")
VERSIONED = re.compile(r".*[/@._-]v?\d+(?:\.\d+)*")  # for example "stock-list/v1"
MODE = re.compile(r"json|format|output|machine", re.IGNORECASE)
WARNING = re.compile(r"skipped|warning", re.IGNORECASE)


def trees(folder):
    found = []
    for path in sorted(folder.rglob("*.py")):
        name = path.relative_to(folder)
        if name.parts[0] in (".standards", "tests") or name.name.startswith("test_"):
            continue
        try:
            found.append(ast.parse(path.read_text("utf-8", "replace")))
        except (SyntaxError, ValueError, RecursionError, MemoryError):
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
    return isinstance(call.func, ast.Attribute) and call.func.attr == "write" and \
        name_of(call.func.value) == "stdout"


def warns_on_stdout(tree):
    """A warning on standard output while the program prints JSON. The older table may
    keep it there: other programs do not read that one."""
    names = {name_of(t) for n in ast.walk(tree) if isinstance(n, ast.Assign) and
             is_text(n.value) and says_warning(n.value) for t in n.targets} - {""}
    helpers = {f.name for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) and any(
        isinstance(c, ast.Call) and to_stdout(c) and mentions(c.args, {a.arg for a in f.args.args})
        for c in ast.walk(f))}
    for call in json_mode_calls(tree):
        given = [*call.args, *(k.value for k in call.keywords)]
        if name_of(call.func) in ("basicConfig", "StreamHandler") and \
                any(name_of(a) == "stdout" for a in given):
            return True
        if (to_stdout(call) or name_of(call.func) in helpers) and any(
                is_text(a) and says_warning(a) or name_of(a) in names for a in call.args):
            return True
    return False


def mentions(nodes, names):
    return any(isinstance(n, ast.Name) and n.id in names for a in nodes for n in ast.walk(a))


def json_branch(test):
    """True if a condition selects JSON, False if it selects the table, None for others."""
    words = [w for n in ast.walk(test) for w in (
        getattr(n, "attr", None), getattr(n, "id", None), getattr(n, "value", None))
        if isinstance(w, str)]
    if not any(map(MODE.search, words)):
        return None
    turned = sum(isinstance(n, (ast.Not, ast.NotEq)) for n in ast.walk(test)) % 2 == 1
    other = any(w in ("table", "text", "plain", "human") for w in words)
    return turned == other


def leaves(statement):
    """Whether the program goes no further after this branch."""
    last = statement.body[-1]
    return isinstance(last, (ast.Return, ast.Raise)) or isinstance(last, ast.Expr) and \
        isinstance(last.value, ast.Call) and name_of(last.value.func) == "exit"


def json_mode_calls(tree):
    """The calls that the program can reach from its start when it prints JSON."""
    functions = {n.name: n for n in ast.walk(tree)
                 if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    todo, seen = [tree], set()
    while todo:
        for call in calls_below(todo.pop()):
            yield call
            name = name_of(call.func)
            if name in functions and name not in seen:
                seen.add(name)
                todo.append(functions[name])


def calls_below(node):
    """The calls in one body, without the table's branch and without inner functions."""
    if isinstance(node, ast.Call):
        yield node
    skipped = None
    if isinstance(node, ast.If):
        skipped = {True: "orelse", False: "body"}.get(json_branch(node.test))
    for field, value in ast.iter_fields(node):
        if field == skipped:
            continue
        for item in value if isinstance(value, list) else [value]:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) or \
                    not isinstance(item, ast.AST):
                continue
            yield from calls_below(item)
            if isinstance(item, ast.If) and json_branch(item.test) and leaves(item):
                break  # the JSON is printed, and the rest belongs to the table


def is_text(node):
    """A text to print; a list or a dictionary is data for the JSON."""
    return isinstance(node, (ast.Constant, ast.JoinedStr, ast.BinOp, ast.Call)) and \
        not any(map(is_json, ast.walk(node)))


def is_json(node):
    return isinstance(node, ast.Call) and name_of(node.func) in ("dumps", "dump")


def has_version(tree):
    """A key such as version or schema_version in what the program builds."""
    keys, texts = [], []
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            keys += [k.value for k in node.keys if isinstance(k, ast.Constant)]
            texts += [v.value for v in node.values if isinstance(v, ast.Constant)]
        elif isinstance(node, ast.Call) and name_of(node.func) == "dict":
            keys += [k.arg for k in node.keywords]
        elif isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Store) and \
                isinstance(node.slice, ast.Constant):
            keys.append(node.slice.value)
        elif isinstance(node, ast.ClassDef):  # a dataclass or a typed dictionary
            keys += [n.target.id for n in node.body if isinstance(n, ast.AnnAssign) and
                     isinstance(n.target, ast.Name)]
    return any(isinstance(k, str) and VERSION_KEY.fullmatch(k) for k in keys) or \
        any(isinstance(v, str) and VERSIONED.fullmatch(v) for v in texts)


def is_clean(tree):
    try:
        return not warns_on_stdout(tree)
    except RecursionError:  # code nested so deeply needs a person's look
        return False


def main(folder):
    code = trees(folder)
    works = any(is_json(n) for tree in code for n in ast.walk(tree))
    print(json.dumps({
        "prints-json": works,
        "clean-output": works and all(map(is_clean, code)),
        "versioned": works and any(map(has_version, code)),
    }))


main(Path(sys.argv[1]))
