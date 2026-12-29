"""The use case: a customer places an order."""
from shop.application.ports import Messages, Orders
from shop.domain.order import Order


def place_order(order: Order, orders: Orders, messages: Messages) -> int:
    if not order.positions:
        raise ValueError("an order needs at least one position")
    orders.save(order)
    messages.send(order.mail, f"Thank you. Your order {order.number} costs {order.total()} cents.")
    return order.total()
