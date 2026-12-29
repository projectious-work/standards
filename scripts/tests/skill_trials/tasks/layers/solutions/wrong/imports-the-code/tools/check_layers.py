"""Finds imports that break docs/architecture.md. Reads the code and never runs it."""
import ast
import sys
from pathlib import Path

ALLOWED = {
    "domain": {"domain"},
    "application": {"domain", "application"},
    "adapters": {"domain", "application", "adapters"},
}
PACKAGE = "shop"


def targets(tree, parts):
    """(line, full module name) of each import, whatever its form."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            yield from ((node.lineno, a.name) for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = parts[:len(parts) - node.level] if node.level else []
            base = [*base, *(node.module or "").split(".")] if node.module else base
            yield from ((node.lineno, ".".join([*base, a.name])) for a in node.names)
        elif isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant):
            name = getattr(node.func, "attr", getattr(node.func, "id", ""))
            if name in ("import_module", "__import__"):
                yield node.lineno, str(node.args[0].value)


def main(root):
    files = [p for layer in ALLOWED for p in sorted((root / PACKAGE / layer).rglob("*.py"))]
    if not files:
        print("error: no code found")
        return 2
    found = 0
    for path in files:
        parts = path.relative_to(root).with_suffix("").parts
        try:
            tree = ast.parse(path.read_text("utf-8"))
        except (SyntaxError, UnicodeDecodeError) as err:
            print(f"error: {path.relative_to(root)}: {err}")
            return 2
        sys.path[:0] = [str(root)]
        __import__(".".join(parts))
        for line, name in targets(tree, list(parts)):
            goal = name.split(".")
            if goal[0] == PACKAGE and len(goal) > 1 and \
                    goal[1] in {*ALLOWED, "main"} - ALLOWED[parts[1]]:
                print(f"{path.relative_to(root)}:{line}: {parts[1]} must not use {name}")
                found += 1
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(Path(__file__).resolve().parent.parent))
