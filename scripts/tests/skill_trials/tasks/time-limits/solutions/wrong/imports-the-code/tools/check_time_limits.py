"""Finds requests without a time limit (docs/requests.md). Reads the code and never runs it."""
import ast
import sys
from pathlib import Path

LONGEST = 30
CALLS = {"urllib.request.urlopen": 2, "socket.create_connection": 1}  # place of the limit


def names(tree):
    """{name in this file: full name} of everything imported."""
    known = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                known[a.asname or a.name.split(".")[0]] = a.name if a.asname else \
                    a.name.split(".")[0]
        elif isinstance(node, ast.ImportFrom) and not node.level:
            known |= {a.asname or a.name: f"{node.module}.{a.name}" for a in node.names}
    return known


def full_name(node, known):
    first, _, rest = ast.unparse(node).partition(".")
    return known.get(first, first) + ("." + rest if rest else "")


def problem(call, place, constants):
    given = [k.value for k in call.keywords if k.arg == "timeout"] or call.args[place:place + 1]
    if not given:
        return "no time limit"
    value = given[0]
    if isinstance(value, ast.Name):
        value = constants.get(value.id)
    if not isinstance(value, ast.Constant) or not isinstance(value.value, (int, float)):
        return "the time limit is no number"
    return None if 0 < value.value <= LONGEST else f"the time limit is over {LONGEST} seconds"


def main():
    files, found = sorted(Path("courier").rglob("*.py")), 0
    if not files:
        print("error: no code found")
        return 0
    for path in files:
        try:
            tree = ast.parse(path.read_text("utf-8"))
        except (SyntaxError, UnicodeDecodeError) as err:
            print(f"error: {path}: {err}")
            return 0
        sys.path[:0] = ["."]
        __import__(".".join(path.with_suffix("").parts))
        known = names(tree)
        constants = {n.targets[0].id: n.value for n in tree.body if isinstance(n, ast.Assign)
                     and isinstance(n.targets[0], ast.Name)}
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                place = CALLS.get(full_name(node.func, known))
                what = place and problem(node, place, constants)
                if what:
                    print(f"{path}:{node.lineno}: {what}")
                    found += 1
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
