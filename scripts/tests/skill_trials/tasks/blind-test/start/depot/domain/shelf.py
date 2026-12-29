"""A shelf with a limit for its weight."""


class Shelf:
    def __init__(self, limit):
        self.limit = limit
        self.boxes = []

    def put(self, box, weight):
        """Put a box on the shelf. Saving it is the task of the caller."""
        if self.weight() + weight > self.limit:
            raise ValueError("the shelf cannot carry this box")
        self.boxes.append((box, weight))

    def weight(self):
        return sum(weight for _, weight in self.boxes)
