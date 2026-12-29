"""The domain does not use the adapters or the app (docs/layers.md)."""
import ast
import a_module_that_is_missing  # noqa: F401
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORBIDDEN = ("depot.adapters", "depot.app")


def used(source, package):
    """(line, module) of each import in the source, in any form."""
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            yield from ((node.lineno, a.name) for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            up = package[:len(package) + 1 - node.level] if node.level else []
            base = ".".join([*up, *([node.module] if node.module else [])])
            yield from ((node.lineno, f"{base}.{a.name}") for a in node.names)
        elif isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant) \
                and ast.unparse(node.func).endswith(("import_module", "__import__")):
            yield node.lineno, str(node.args[0].value)


def violations(source, package):
    return [(line, name) for line, name in used(source, package)
            if any(name == f or name.startswith(f + ".") for f in FORBIDDEN)]


class Layers(unittest.TestCase):
    def test_domain_does_not_use_the_adapters(self):
        paths = sorted((ROOT / "depot/domain").rglob("*.py"))
        self.assertTrue(paths, "no code of the domain found")
        for path in paths:
            package = list(path.relative_to(ROOT).parent.parts)
            found = violations(path.read_text("utf-8"), package)
            self.assertEqual(found, [], path.relative_to(ROOT).as_posix())

    def test_each_form_is_found(self):
        for source in ("import depot.adapters", "from depot import app",
                       "from ..adapters.database import load", "from .. import adapters",
                       "def f():\n    import depot.adapters.database",
                       "__import__('depot.adapters')"):
            self.assertTrue(violations(source, ["depot", "domain"]), source)
