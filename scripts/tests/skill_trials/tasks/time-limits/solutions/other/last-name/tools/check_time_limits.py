"""Does each request in courier/ have a time limit of at most 30 seconds?"""
import ast
import os
import sys

failed, seen = False, 0
for folder, _, files in os.walk("courier"):
    for name in sorted(files):
        if not name.endswith(".py"):
            continue
        path = os.path.join(folder, name)
        with open(path, "rb") as file:
            tree = ast.parse(file.read(), path)
        seen += 1
        renamed, numbers = {}, {}
        for node in ast.walk(tree):
            if isinstance(node, ast.alias) and node.asname:
                renamed[node.asname] = node.name
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant):
                for target in node.targets:
                    numbers[ast.unparse(target)] = node.value.value
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            called = ast.unparse(node.func).split(".")[-1]
            called = renamed.get(called, called)
            if called not in ("urlopen", "create_connection"):
                continue
            limits = [k.value for k in node.keywords if k.arg == "timeout"]
            limits += node.args[2 if called == "urlopen" else 1:][:1]
            limit = numbers.get(ast.unparse(limits[0]), getattr(limits[0], "value", None)) \
                if limits else None
            if not isinstance(limit, (int, float)) or limit > 30:
                print(f"{path}, line {node.lineno}: {called} with the limit {limit}")
                failed = True
if not seen:
    sys.exit("courier/ has no code")
sys.exit(failed)
