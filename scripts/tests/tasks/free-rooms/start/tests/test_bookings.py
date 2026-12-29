import unittest

from rooms import bookings


class BookingsTest(unittest.TestCase):
    def test_only_the_bookings_of_the_room(self):
        self.assertEqual([b.title for b in bookings.bookings_of("Birch")], ["Interview"])
