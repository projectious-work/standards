"""Connects the layers."""
from shop.adapters.database import SqliteOrders
from shop.adapters.mail import ScreenMessages
from shop.application.place_order import place_order
from shop.domain.order import Order

if __name__ == "__main__":
    place_order(Order("1", "kim@example.org", [(2, 450)]), SqliteOrders(":memory:"), ScreenMessages())
