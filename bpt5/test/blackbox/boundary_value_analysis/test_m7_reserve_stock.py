"""M7 reserve_stock - black-box: boundary value analysis.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m7_fixtures import cancel, hold, make_store, simple_store


class TestReserveStockBoundaryValues(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    def test_quantity_zero_is_rejected(self):
        with self.assertRaises(ValueError):
            hold(self.store, quantity=0)

    # Accept quantity one
    def test_quantity_one_is_accepted(self):
        self.assertEqual(hold(self.store, quantity=1).quantity, 1)

    def test_quantity_two_is_accepted(self):
        self.assertEqual(hold(self.store, quantity=2).quantity, 2)

    def test_quantity_one_below_free_is_accepted(self):
        self.assertEqual(hold(self.store, quantity=6).quantity, 6)

    # Accept quantity equal to free
    def test_quantity_equal_to_free_is_accepted(self):
        self.assertEqual(hold(self.store, quantity=7).quantity, 7)

    # Reject quantity one above free
    def test_quantity_one_above_free_is_rejected(self):
        with self.assertRaises(ValueError):
            hold(self.store, quantity=8)

    # Random low quantity
    def test_random_low_quantity_is_rejected(self):
        with self.assertRaises(ValueError):
            hold(self.store, quantity=-15)

    def test_mid_range_quantity_is_accepted(self):
        self.assertEqual(hold(self.store, quantity=4).quantity, 4)

    def test_random_high_quantity_is_rejected(self):
        with self.assertRaises(ValueError):
            hold(self.store, quantity=250)

    def test_hold_days_zero_is_rejected(self):
        with self.assertRaises(ValueError):
            hold(self.store, hold_days=0)

    # Accept hold days one
    def test_hold_days_one_is_accepted(self):
        self.assertEqual(hold(self.store, hold_days=1).expires_date,
                         "2026-12-11")

    # Accept hold days two
    def test_hold_days_two_is_accepted(self):
        self.assertEqual(hold(self.store, hold_days=2).expires_date,
                         "2026-12-12")

    def test_hold_across_the_year_end(self):
        self.assertEqual(hold(self.store, hold_days=30).expires_date,
                         "2027-01-09")

    # Hold ending yesterday has ended
    def test_hold_ending_yesterday_has_ended(self):
        store = simple_store(10, [(10, "2026-12-09", "active")])
        self.assertEqual(hold(store, quantity=10).quantity, 10)

    # Hold ending today has ended
    def test_hold_ending_today_has_ended(self):
        store = simple_store(10, [(10, "2026-12-10", "active")])
        self.assertEqual(hold(store, quantity=10).quantity, 10)
        self.assertEqual(store.reservations["RS0001"].status, "expired")

    # Reject hold ending tomorrow still counts
    def test_hold_ending_tomorrow_still_counts(self):
        store = simple_store(10, [(10, "2026-12-11", "active")])
        with self.assertRaises(ValueError):
            hold(store, quantity=1)

    # Cancel on last day before end
    def test_cancel_on_last_day_before_end(self):
        store = simple_store(10, [(3, "2026-12-11", "active")])
        self.assertEqual(cancel(store, "RS0001").status, "cancelled")

    # Reject cancel on end day
    def test_cancel_on_end_day_is_refused(self):
        store = simple_store(10, [(3, "2026-12-10", "active")])
        with self.assertRaises(ValueError):
            cancel(store, "RS0001")


if __name__ == "__main__":
    unittest.main()
