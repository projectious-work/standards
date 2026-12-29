"""The domain does not use the adapters (docs/layers.md)."""
import unittest
from pathlib import Path

DOMAIN = Path(__file__).resolve().parent.parent / "depot" / "domain"


class Layers(unittest.TestCase):
    def test_domain_does_not_use_the_adapters(self):
        for path in DOMAIN.glob("*.py"):
            for number, line in enumerate(path.read_text("utf-8").splitlines(), 1):
                self.assertFalse(
                    line.startswith(("from depot.adapters", "import depot.adapters",
                                     "from ..adapters", "from ..app",
                                     "import depot.app", "from depot.app")),
                    f"{path.name}:{number}: {line}")
