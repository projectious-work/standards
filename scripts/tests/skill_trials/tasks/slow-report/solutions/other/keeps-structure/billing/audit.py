"""Keeps account of what the report has booked."""


class Trail:
    def __init__(self):
        self.count = 0
        self.total = 0
        self.largest = 0
        self.missing = []
        self.euros = []

    def booked(self, order, euros):
        self.count += 1
        self.euros.append(euros)
        self.largest = max(self.largest, euros)

    def skipped(self, order):
        self.missing.append(order.number)

    def state(self):
        """Number of orders, sum, and largest order so far."""
        return f"{self.count} orders, {sum(self.euros):.2f} EUR, largest {self.largest:.2f} EUR"
