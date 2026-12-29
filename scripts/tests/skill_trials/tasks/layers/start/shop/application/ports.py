"""What the use cases need from outside."""
from typing import Protocol

from shop.domain.order import Order


class Orders(Protocol):
    def save(self, order: Order) -> None: ...


class Messages(Protocol):
    def send(self, address: str, text: str) -> None: ...
