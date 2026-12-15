from datetime import date
from math import isnan
import unittest

from build import label
from features import features


class Boundaries(unittest.TestCase):
    def test_window_and_ties(self):
        day = date(2025, 3, 1)
        old = [(date(2024, 2, 29), 20000)]
        valid = [(date(2024, 3, 1), 10000)] * 20
        today = [(day, 20000)]
        self.assertIsNone(label(old + valid[:19] + today, day, 11000))
        self.assertEqual(label(valid, day, 10000), 0)
        self.assertEqual(label(valid + today * 21, day, 11000), 1)

    def test_missing_and_zero(self):
        lot = dict(zipcode="11370", bldgclass="A5", lotarea=1800, bldgarea=1224,
                   unitstotal="0", yearbuilt="0")
        row = features(lot, date(2025, 5, 15))
        self.assertTrue(isnan(row["age"]))
        self.assertTrue(isnan(row["area_per_unit"]))
        self.assertEqual(row["unitstotal"], 0)
        lot.update(yearbuilt=1945, unitstotal=1)
        row = features(lot, date(2025, 5, 15))
        self.assertEqual((row["age"], row["area_per_unit"]), (80, 1224))
