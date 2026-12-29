"""Finds a shelf for a box."""
from .shelf import Shelf


def find_shelf(shelves: list[Shelf], weight: int) -> Shelf | None:
    """The fullest shelf that can still carry the box."""
    fitting = [s for s in shelves if s.weight() + weight <= s.limit]
    return max(fitting, key=Shelf.weight, default=None)
