"""Switches of the service. The file named in SHOP_FLAGS is read for each request, so a
change needs no new version and no restart."""
import json
import logging
import os
from pathlib import Path


class Flags:
    def __init__(self, path: str | None = None) -> None:
        self.path = path or os.environ.get("SHOP_FLAGS", "")

    def customers(self, name: str) -> list[str]:
        """The customers for whom a switch is on; none when the file cannot be read."""
        try:
            return list(json.loads(Path(self.path).read_text("utf-8"))[name])
        except (OSError, ValueError, KeyError, TypeError):
            logging.getLogger(__name__).warning("%s: no value, stays off", name)
            return []
