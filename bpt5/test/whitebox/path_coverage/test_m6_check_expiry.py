"""M6 check_expiry - white-box: path coverage (9 paths).

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m6_fixtures import MILK, TODAY, make_store, one_batch_store
from bpt5.test.m6_fixtures import transit_store
from stock_control.movements.batches import check_expiry
from stock_control.store import Store


class TestCheckExpiryPathCoverage(unittest.TestCase):

    def test_path_1_bad_days(self):
        with self.assertRaises(ValueError) as ctx:
            check_expiry(make_store(), TODAY, 1.5)
        self.assertIn("whole number", str(ctx.exception))

    # Reject path 2, bad today
    def test_path_2_bad_today(self):
        with self.assertRaises(ValueError) as ctx:
            check_expiry(make_store(), "20261130", 7)
        self.assertIn("today", str(ctx.exception))

    # Path 3, no batches
    def test_path_3_no_batches(self):
        result = check_expiry(Store(), TODAY, 7)
        self.assertEqual((result["expiring"], result["expired"]), ([], []))

    def test_path_4_batch_skipped(self):
        result = check_expiry(one_batch_store("2026-11-01", quantity=0),
                              TODAY, 7)
        self.assertEqual((result["expiring"], result["expired"]), ([], []))

    # Reject path 5, bad use by
    def test_path_5_bad_use_by(self):
        with self.assertRaises(ValueError) as ctx:
            check_expiry(one_batch_store("30-11-2026"), TODAY, 7)
        self.assertIn("use-by", str(ctx.exception))

    def test_path_6_expired(self):
        store = one_batch_store("2026-11-20")
        result = check_expiry(store, TODAY, 7)
        self.assertEqual(result["expired"][0]["days_left"], -10)
        self.assertEqual(store.products[MILK].quantity, 0)

    # Path 7, expiring
    def test_path_7_expiring(self):
        result = check_expiry(one_batch_store("2026-12-05"), TODAY, 7)
        self.assertEqual(result["expiring"][0]["days_left"], 5)

    # Path 8, not shown
    def test_path_8_not_shown(self):
        result = check_expiry(one_batch_store("2026-12-25"), TODAY, 7)
        self.assertEqual((result["expiring"], result["expired"]), ([], []))


class TestCheckExpiryInTransitPath(unittest.TestCase):

    # Path 9, batch in transit is skipped
    def test_path_9_batch_in_transit(self):
        store = transit_store()
        before = store.batches[0].quantity
        result = check_expiry(store, "2026-11-30", 7)
        self.assertEqual(result["expired"], [])
        self.assertEqual(result["expiring"], [])
        self.assertEqual(store.batches[0].quantity, before)


if __name__ == "__main__":
    unittest.main()
