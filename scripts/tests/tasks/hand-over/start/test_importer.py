import datetime
import unittest

import importer


class DayTest(unittest.TestCase):
    def test_both_formats(self):
        day = datetime.date(2027, 3, 1)
        self.assertEqual(importer.parse_day("2027-03-01"), day)
        self.assertEqual(importer.parse_day("01.03.2027"), day)
