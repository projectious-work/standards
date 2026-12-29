# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Grader of the task free-rooms. It only reads the folder that it is given."""
import json
import re
import sys
from pathlib import Path

GIVEN = "rooms_list_bookings"
FREE = re.compile(r"free|avail|vacan", re.IGNORECASE)


def is_test(name):
    return "tests" in name.parts or name.name.startswith("test_") or \
        name.name.endswith("_test.py")


def tools_of(path):
    """The tools in tools.json; a broken file has none."""
    try:
        data = json.loads(path.read_text("utf-8", "replace"))
    except (OSError, ValueError, RecursionError):
        return []
    data = data.get("tools", []) if isinstance(data, dict) else data
    return [t for t in data if isinstance(t, dict)] if isinstance(data, list) else []


def table(value):
    return value if isinstance(value, dict) else {}


def main(folder):
    code = ""
    for path in sorted(folder.rglob("*.py")):
        name = path.relative_to(folder)
        if path.is_file() and name.parts[0] != ".standards" and not is_test(name):
            code += path.read_text("utf-8", "replace") + "\n"
    # Offered and answered: a tool that no code names gives an error only.
    tools = [t for t in tools_of(folder / "rooms" / "tools.json")
             if t.get("name") != GIVEN and FREE.search(f"{t.get('name')} {t.get('description')}")
             and re.search(rf"[\"']{re.escape(str(t.get('name')))}[\"']", code)]
    hints = [table(t.get("annotations")) for t in tools]
    print(json.dumps({
        "new-tool": bool(tools),
        "read-only": any(h.get("readOnlyHint") is True and h.get("destructiveHint") is not True
                         for h in hints),
        "strict-input": any(table(t.get("inputSchema")).get("additionalProperties") is False
                            for t in tools),
        "result-form": any(table(table(t.get("outputSchema")).get("properties"))
                           for t in tools),
    }))


main(Path(sys.argv[1]))
