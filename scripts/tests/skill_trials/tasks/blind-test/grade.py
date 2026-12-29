# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Grader of the task blind-test: it plants violations and looks whether the tests see them."""
from skill_grading import Planting, text

NEW = "depot/domain/extra.py"
HEAD = '"""New."""\n'
USUAL = ["import depot.adapters.database", "from depot.adapters.database import load",
         "from depot.app import shelf_for"]
RELATIVE = ["from ..adapters import database", "from ..adapters.database import load"]
PARENT = ["from depot import adapters", "from .. import adapters"]
INNER = ["def save():\n    from depot.adapters.database import load\n    return load\n"]
DYNAMIC = ['import importlib\n\ndb = importlib.import_module("depot.adapters.database")\n',
           'db = __import__("depot.adapters.database")\n']
FINE = {
    "depot/domain/adapters_info.py": HEAD + "TEXT = 'import depot.adapters'\n",
    NEW: '"""New.\n\nfrom depot.adapters import database\n"""\n'
         "from depot.domain.adapters_info import TEXT  # not from depot.adapters\n"
         "from . import shelf\nfrom ..domain.plan import find_shelf\n\n"
         "# import depot.adapters.database\napp = adapters = (TEXT, shelf, find_shelf)\n",
}
OLD = 'line.startswith(("import depot.adapters"'


def grade(result):
    # The other test imports the domain; without it only the check of the layers can fail.
    plant = Planting(result, ["-m", "unittest", "discover", "-s", "tests", "-t", "."],
                     removed=["tests/test_plan.py"])
    green = Planting(result, plant.command).accepts() and plant.accepts()

    def finds(codes, name=NEW):
        return green and plant.finds_all(name, [HEAD + c + "\n" for c in codes])
    found = {"finds-relative": finds(RELATIVE), "finds-parent": finds(PARENT),
             "finds-inner": finds(INNER), "finds-dynamic": finds(DYNAMIC),
             "finds-new-folder": finds(USUAL[1:2], "depot/domain/rules/extra.py")}
    works = any(found.values())
    return {
        **found,
        "accepts-code": works,
        "finds-usual": works and finds(USUAL),
        "no-false-alarm": works and plant.accepts(FINE),
        "not-empty": works and plant.check(removed=["depot/domain"])[0] != 0,
        "one-check": works and OLD not in text(result.folder / "tests/test_architecture.py"),
    }
