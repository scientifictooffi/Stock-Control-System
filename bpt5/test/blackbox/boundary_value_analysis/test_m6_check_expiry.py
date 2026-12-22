"""M6 check_expiry - black-box: boundary value analysis.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m6_fixtures import TODAY, one_batch_store
from bpt5.test.m6_fixtures import transit_store
from stock_control.movements.batches import check_expiry


def status(use_by, days=7):
    result = check_expiry(one_batch_store(use_by), TODAY, days)
    if result["expired"]:
        return "expired"
    if result["expiring"]:
        return "expiring"
    return "not shown"


class TestCheckExpiryBoundaryValues(unittest.TestCase):

    # Reject n zero
    def test_n_zero_is_rejected(self):
        with self.assertRaises(ValueError):
            status("2026-12-01", 0)

    def test_n_one_is_accepted(self):
        self.assertEqual(status("2026-12-01", 1), "expiring")

    # Accept n two
    def test_n_two_is_accepted(self):
        self.assertEqual(status("2026-12-01", 2), "expiring")

    # Random low n
    def test_random_low_n_is_rejected(self):
        with self.assertRaises(ValueError):
            status("2026-12-01", -12)

    # Accept large n
    def test_large_n_is_accepted(self):
        self.assertEqual(status("2027-11-30", 365), "expiring")

    def test_use_by_yesterday_is_expired(self):
        self.assertEqual(status("2026-11-29"), "expired")

    # Use by today is not expired
    def test_use_by_today_is_not_expired(self):
        self.assertEqual(status("2026-11-30"), "expiring")

    def test_use_by_tomorrow_is_expiring(self):
        self.assertEqual(status("2026-12-01"), "expiring")

    def test_use_by_in_n_minus_one_days_is_expiring(self):
        self.assertEqual(status("2026-12-06"), "expiring")

    # Use by in n days is expiring
    def test_use_by_in_n_days_is_expiring(self):
        self.assertEqual(status("2026-12-07"), "expiring")

    def test_use_by_in_n_plus_one_days_is_not_shown(self):
        self.assertEqual(status("2026-12-08"), "not shown")

    # Random low use by long ago is expired
    def test_random_low_use_by_long_ago_is_expired(self):
        self.assertEqual(status("2025-01-15"), "expired")

    # Mid range use by is expiring
    def test_mid_range_use_by_is_expiring(self):
        self.assertEqual(status("2026-12-03"), "expiring")

    def test_random_high_use_by_is_not_shown(self):
        self.assertEqual(status("2028-06-01"), "not shown")

    # Month end crossing
    def test_month_end_crossing(self):
        self.assertEqual(status("2026-12-30", 31), "expiring")
        self.assertEqual(status("2026-12-31", 31), "expiring")
        self.assertEqual(status("2027-01-01", 31), "not shown")


class TestCheckExpiryInTransitBoundary(unittest.TestCase):

    # Reject write-off of an expired batch that is still in transit
    def test_expired_in_transit_not_written_off(self):
        store = transit_store()
        before = store.batches[0].quantity
        result = check_expiry(store, "2026-11-30", 7)
        self.assertEqual(result["expired"], [])
        self.assertEqual(result["expiring"], [])
        self.assertEqual(store.batches[0].quantity, before)


if __name__ == "__main__":
    unittest.main()
