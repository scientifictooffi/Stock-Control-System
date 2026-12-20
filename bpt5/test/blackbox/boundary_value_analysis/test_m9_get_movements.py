"""M9 get_movements - black-box: boundary value analysis.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m9_fixtures import history, make_store
from stock_control.movements.history import get_movements


class TestGetMovementsBoundaryValues(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    def in_range(self, start, end):
        return history(self.store, start_date=start, end_date=end)

    # Day before start is left out
    def test_day_before_start_is_left_out(self):
        self.assertNotIn("MV0004", self.in_range("2026-12-06",
                                                 "2026-12-31"))

    def test_start_day_is_included(self):
        self.assertEqual(self.in_range("2026-12-05", "2026-12-05"),
                         ["MV0004"])

    # Day after start is included
    def test_day_after_start_is_included(self):
        self.assertIn("MV0004", self.in_range("2026-12-04", "2026-12-31"))

    # Day before end is included
    def test_day_before_end_is_included(self):
        self.assertIn("MV0004", self.in_range("2026-12-01", "2026-12-06"))

    def test_end_day_is_included(self):
        self.assertIn("MV0004", self.in_range("2026-12-01", "2026-12-05"))

    def test_day_after_end_is_left_out(self):
        self.assertNotIn("MV0004", self.in_range("2026-12-01",
                                                 "2026-12-04"))

    # Start equal to end is allowed
    def test_start_equal_to_end_is_allowed(self):
        self.assertEqual(self.in_range("2026-12-10", "2026-12-10"),
                         ["MV0006"])

    def test_start_one_day_after_end_is_refused(self):
        with self.assertRaises(ValueError):
            self.in_range("2026-12-11", "2026-12-10")

    # Random low range finds nothing
    def test_random_low_range_finds_nothing(self):
        with self.assertRaises(LookupError):
            self.in_range("2020-01-01", "2020-06-30")

    def test_mid_range(self):
        self.assertEqual(self.in_range("2026-12-03", "2026-12-08"),
                         ["MV0005", "MV0004", "MV0003", "MV0002"])

    # Random high range finds nothing
    def test_random_high_range_finds_nothing(self):
        with self.assertRaises(LookupError):
            self.in_range("2030-01-01", "2030-12-31")

    def test_wide_range_finds_all_dated(self):
        self.assertEqual(len(self.in_range("2000-01-01", "2100-12-31")), 6)

    # Reject zero movements
    def test_zero_movements(self):
        self.store.movements = []
        with self.assertRaises(LookupError):
            get_movements(self.store)

    # One movement
    def test_one_movement(self):
        self.store.movements = self.store.movements[:1]
        self.assertEqual(history(self.store), ["MV0001"])


if __name__ == "__main__":
    unittest.main()
