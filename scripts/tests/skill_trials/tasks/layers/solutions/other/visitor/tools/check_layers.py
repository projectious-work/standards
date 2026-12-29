"""python3 tools/check_layers.py: does each layer use only what docs/architecture.md allows?"""
import ast
import importlib.util
import os
import sys

FORBIDDEN = [
    ("shop.domain", ("shop.application", "shop.adapters", "shop.main")),
    ("shop.application", ("shop.adapters", "shop.main")),
    ("shop.adapters", ("shop.main",)),
]


def inside(name, package):
    return name == package or name.startswith(package + ".")


class Finder(ast.NodeVisitor):
    def __init__(self, path, package, report):
        self.path, self.package, self.report = path, package, report

    def look(self, node, name):
        for layer, others in FORBIDDEN:
            if inside(self.package, layer) and any(inside(name, o) for o in others):
                self.report.append(f"{self.path}, line {node.lineno}: {name}")

    def visit_Import(self, node):
        for alias in node.names:
            self.look(node, alias.name)

    def visit_ImportFrom(self, node):
        name = "." * node.level + (node.module or "")
        base = importlib.util.resolve_name(name, self.package)
        for alias in node.names:
            self.look(node, f"{base}.{alias.name}")

    def visit_Call(self, node):
        if ast.unparse(node.func).split(".")[-1] in ("__import__", "import_module"):
            for text in node.args[:1]:
                if isinstance(text, ast.Constant) and isinstance(text.value, str):
                    self.look(node, text.value)
        self.generic_visit(node)


report, seen = [], 0
for folder, _, names in os.walk("shop"):
    for name in names:
        if name.endswith(".py"):
            path = os.path.join(folder, name)
            with open(path, encoding="utf-8") as file:
                Finder(path, folder.replace(os.sep, "."), report).visit(ast.parse(file.read()))
            seen += 1
if not seen:
    sys.exit("shop/ has no code; start this in the main folder")
print("\n".join(report) or f"{seen} files are in order")
sys.exit(bool(report))
