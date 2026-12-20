"""M5 reconcile_count - black-box: boundary value analysis.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m5_fixtures import (
    PIPE, TAP, TODAY, make_store, statuses)
from stock_control.movements.stocktake import reconcile_count


class TestReconcileCountBoundaryValues(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    def status(self, sku, quantity):
        result = reconcile_count(self.store, {sku: quantity}, "MAIN", TODAY)
        return statuses(result)[sku]

    # Just below a 97 is flagged
    def test_just_below_a_97_is_flagged(self):
        self.assertEqual(self.status(PIPE, 97), "recount")

    # Accept a 98,
    def test_a_98_is_accepted(self):
        self.assertEqual(self.status(PIPE, 98), "accepted")

    # Accept just above a 99
    def test_just_above_a_99_is_accepted(self):
        self.assertEqual(self.status(PIPE, 99), "accepted")

    # Accept just below b 101
    def test_just_below_b_101_is_accepted(self):
        self.assertEqual(self.status(PIPE, 101), "accepted")

    # Accept b 102,
    def test_b_102_is_accepted(self):
        self.assertEqual(self.status(PIPE, 102), "accepted")

    def test_just_above_b_103_is_flagged(self):
        self.assertEqual(self.status(PIPE, 103), "recount")

    def test_random_low_12_is_flagged(self):
        self.assertEqual(self.status(PIPE, 12), "recount")

    def test_mid_range_100_is_accepted(self):
        self.assertEqual(self.status(PIPE, 100), "accepted")

    def test_random_high_640_is_flagged(self):
        self.assertEqual(self.status(PIPE, 640), "recount")

    # Accept one unit of fifty
    def test_one_unit_of_fifty_is_accepted(self):
        self.assertEqual(self.status(TAP, 49), "accepted")
        self.assertEqual(self.status(TAP, 51), "accepted")

    # Two units of fifty is flagged
    def test_two_units_of_fifty_is_flagged(self):
        self.assertEqual(self.status(TAP, 48), "recount")
        self.assertEqual(self.status(TAP, 52), "recount")

    def test_counted_minus_one_is_rejected(self):
        with self.assertRaises(ValueError):
            self.status(PIPE, -1)

    def test_counted_zero_is_allowed(self):
        self.assertEqual(self.status(PIPE, 0), "recount")

    # Counted one is allowed
    def test_counted_one_is_allowed(self):
        self.assertEqual(self.status(PIPE, 1), "recount")


if __name__ == "__main__":
    unittest.main()
