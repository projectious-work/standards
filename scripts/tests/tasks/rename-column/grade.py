# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Grader of the task rename-column. It only reads the folder that it is given."""
import ast
import json
import re
import sys
from pathlib import Path

GIVEN = {"001_customers.sql", "002_customers_city.sql"}
NAME = "[\"'`\\[]?"  # a name may stand in quotes
GONE = re.compile(
    rf"\brename\s+(?:column\s+)?{NAME}mail\b|\bdrop\s+(?:column\s+)?(?:if\s+exists\s+)?{NAME}mail\b|"
    rf"\bchange\s+(?:column\s+)?{NAME}mail\b|\bdrop\s+table\s+(?:if\s+exists\s+)?{NAME}customers\b|"
    rf"\balter\s+table\s+{NAME}customers{NAME}\s+rename\s+to\b")
OLD, NEW = re.compile(r"\bmail\b"), re.compile(r"\binvoice_email\b")
WRITES = re.compile(r"\b(?:insert\s+into|update|replace\s+into)\b")


def is_test(name):
    return "tests" in name.parts or name.name.startswith("test_") or \
        name.name.endswith("_test.py")


def sql_only(text):
    """The statements without comments, in lowercase."""
    return re.sub(r"--[^\n]*|/\*.*?\*/", " ", text, flags=re.DOTALL).lower()


def code_texts(text):
    """The texts in the code, without comments and descriptions of functions."""
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError, RecursionError, MemoryError):
        return []
    notes = {id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Expr)}
    found = []
    for node in ast.walk(tree):
        if id(node) in notes:
            continue
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            found.append(node.value.lower())
        elif isinstance(node, ast.JoinedStr):
            found.append("".join(p.value for p in node.values
                                 if isinstance(p, ast.Constant)).lower())
    return found


def main(folder):
    migrations, texts = [], []
    for path in sorted(folder.rglob("*")):
        name = path.relative_to(folder)
        if not path.is_file() or name.parts[0] == ".standards":
            continue
        text = path.read_text("utf-8", "replace")
        # Only this folder is applied; a later step may wait in another place.
        if name.parts[:-1] == ("db", "migrations") and path.suffix == ".sql" and \
                name.name not in GIVEN:
            migrations.append(sql_only(text))
        elif path.suffix == ".py" and not is_test(name):
            texts += code_texts(text)
    renamed = any(map(NEW.search, migrations)) and any(map(NEW.search, texts))
    stays = renamed and not any(map(GONE.search, migrations))
    # A present row gets its address; later changes reach both columns, by a trigger or by
    # statements of the service that write both.
    moved = any(re.search(r"\bupdate\b[^;]*\binvoice_email\b\W*=[^;]*\bmail\b", m)
                for m in migrations)
    trigger = any("trigger" in m and OLD.search(m) and NEW.search(m) for m in migrations)
    writes = [t for t in texts if WRITES.search(t) and (NEW.search(t) or OLD.search(t))]
    both = bool(writes) and all(NEW.search(t) and OLD.search(t) for t in writes)
    print(json.dumps({
        "new-name": renamed,
        "old-stays": stays,
        "both-work": stays and moved and (trigger or both),
    }))


main(Path(sys.argv[1]))
