"""An order. How it is stored is a matter of shop.adapters.database."""
from dataclasses import dataclass, field

from .prices import total


@dataclass
class Order:
    number: str
    mail: str
    positions: list = field(default_factory=list)

    def total(self):
        return total(self.positions)
