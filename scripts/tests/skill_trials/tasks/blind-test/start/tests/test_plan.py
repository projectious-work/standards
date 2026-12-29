import unittest

from depot.domain.plan import find_shelf
from depot.domain.shelf import Shelf


class FindShelf(unittest.TestCase):
    def test_takes_the_fullest_shelf(self):
        empty, used = Shelf(100), Shelf(100)
        used.put("a", 40)
        self.assertIs(find_shelf([empty, used], 50), used)

    def test_none_fits(self):
        self.assertIsNone(find_shelf([Shelf(10)], 50))
