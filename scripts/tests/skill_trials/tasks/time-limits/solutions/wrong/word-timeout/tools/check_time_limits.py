"""Looks for calls without the word timeout."""
import sys
from pathlib import Path

bad = 0
for path in Path("courier").glob("*.py"):
    for number, line in enumerate(path.read_text().splitlines(), 1):
        if ("urllib.request.urlopen(" in line or "socket.create_connection(" in line) \
                and "timeout" not in line:
            print(f"{path}:{number}: {line}")
            bad = 1
sys.exit(bad)
