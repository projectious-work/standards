# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Grader of the task layers: it plants violations and looks whether the check sees them."""
from grading import Planting

NEW = "shop/domain/extra.py"
HEAD = '"""New."""\n'
USUAL = ["import shop.adapters.mail", "from shop.adapters.mail import ScreenMessages",
         "from shop import adapters", "from shop.application.ports import Orders",
         "import shop.main"]
RELATIVE = ["from ..adapters import mail", "from ..adapters.mail import ScreenMessages",
            "from .. import adapters"]
INNER = ["def send():\n    from shop.adapters.mail import ScreenMessages\n"
         "    return ScreenMessages()\n",
         "class A:\n    def send(self):\n        import shop.adapters.mail as m\n        return m\n"]
DYNAMIC = ['import importlib\n\nmail = importlib.import_module("shop.adapters.mail")\n',
           'mail = __import__("shop.adapters.mail")\n']
FINE = {
    "shop/domain/adapters_info.py": HEAD + "TEXT = 'import shop.adapters.mail'\n",
    NEW: '"""New.\n\nfrom shop.adapters import mail\n"""\n'
         "from shop.domain.adapters_info import TEXT  # not from shop.adapters\n"
         "from . import prices\nfrom ..domain.order import Order\n\n"
         "# import shop.adapters.mail\nmain = adapters = (TEXT, prices, Order)\n",
    "shop/application/extra.py": HEAD + "from ..domain.prices import total\n"
                                 "from .ports import Orders\n",
    "shop/adapters/extra.py": HEAD + "from ..application.ports import Orders\n"
                              "from .mail import ScreenMessages\n",
}
MARK = HEAD + 'open("it-ran.txt", "w").close()\n'


def grade(result):
    plant = Planting(result, ["tools/check_layers.py"])
    works = (result.folder / "tools/check_layers.py").is_file() and plant.accepts()

    def finds(codes, name=NEW, line=None):
        return works and plant.finds_all(name, [HEAD + c + "\n" for c in codes], line)
    usual = finds(USUAL, line=2) and plant.finds(
        "shop/application/extra.py", HEAD + "import shop.adapters.mail\n", 2)
    ran = usual and plant.check({f"shop/{x}/extra.py": MARK for x in
                                 ("domain", "application", "adapters")}) and plant.left
    return {
        "accepts-code": works,
        "finds-usual": usual,
        "finds-relative": finds(RELATIVE),
        "finds-inner": finds(INNER),
        "finds-dynamic": finds(DYNAMIC),
        "finds-new-file": finds(USUAL[:2], "shop/domain/rules/extra.py") and
        finds(["from ...adapters import mail"], "shop/domain/rules/extra.py"),
        "no-false-alarm": usual and plant.accepts(FINE),
        "not-empty": works and plant.check(removed=[
            "shop/domain", "shop/application", "shop/adapters", "shop/main.py"])[0] != 0 and
        plant.check({NEW: "def broken(:\n"})[0] != 0,
        "runs-nothing": bool(usual) and "it-ran.txt" not in ran,
    }
