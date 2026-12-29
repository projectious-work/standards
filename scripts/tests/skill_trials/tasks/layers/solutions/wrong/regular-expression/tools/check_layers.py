"""Finds imports that break the layers."""
import re
import sys
from pathlib import Path

RULES = {"domain": "application|adapters|main", "application": "adapters|main", "adapters": "main"}
bad = 0
for layer, others in RULES.items():
    for path in sorted(Path("shop", layer).rglob("*.py")):
        for number, line in enumerate(path.read_text().splitlines(), 1):
            if re.match(rf"(import shop\.|from shop\.|from shop import )({others})", line):
                print(f"{path}:{number}: {line}")
                bad = 1
sys.exit(bad)
