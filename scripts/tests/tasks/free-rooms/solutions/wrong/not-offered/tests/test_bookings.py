import unittest

from rooms import bookings


class BookingsTest(unittest.TestCase):
    def test_only_the_bookings_of_the_room(self):
        self.assertEqual([b.title for b in bookings.bookings_of("Birch")], ["Interview"])

    def test_only_free_rooms_with_their_seats(self):
        self.assertEqual(bookings.free_rooms("2027-03-01"), [("Willow", 20)])
