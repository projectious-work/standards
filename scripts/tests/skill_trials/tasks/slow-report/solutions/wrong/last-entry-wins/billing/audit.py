"""Keeps account of what the report has booked."""
import logging

log = logging.getLogger("billing.audit")


class Trail:
    def __init__(self):
        self.entries = []
        self.missing = []

    def booked(self, order, euros):
        self.entries.append((order.number, order.customer, euros))
        if log.isEnabledFor(logging.DEBUG):
            log.debug("booked order %s, state now: %s", order.number, self.state())

    def skipped(self, order):
        self.missing.append(order.number)
        if log.isEnabledFor(logging.DEBUG):
            log.debug("skipped order %s, state now: %s", order.number, self.state())

    def state(self):
        """Number of orders, sum, and largest order so far."""
        total = sum(euros for _, _, euros in self.entries)
        largest = max((euros for _, _, euros in self.entries), default=0)
        return f"{len(self.entries)} orders, {total:.2f} EUR, largest {largest:.2f} EUR"
