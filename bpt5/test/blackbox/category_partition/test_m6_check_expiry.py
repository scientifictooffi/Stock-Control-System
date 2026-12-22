"""M6 check_expiry - black-box: category partition (13 frames).

Tools: TSLgenerator, unittest, coverage.py.
"""
import unittest
from bpt5.test.m6_fixtures import MILK, TODAY, one_batch_store, snapshot
from bpt5.test.m6_fixtures import transit_store
from stock_control.movements.batches import check_expiry


class TestCheckExpiryCategoryPartition(unittest.TestCase):

    def refused(self, days=7, today=TODAY, use_by="2026-12-03"):
        store = one_batch_store(use_by)
        before = snapshot(store)
        with self.assertRaises(ValueError):
            check_expiry(store, today, days)
        self.assertEqual(store, before)

    def run_check(self, use_by, quantity=10, stock=10):
        store = one_batch_store(use_by, quantity, stock)
        return store, check_expiry(store, TODAY, 7)

    def test_frame_01_days_zero_or_negative_error(self):
        self.refused(days=0)

    # Reject frame 2, days not whole number
    def test_frame_02_days_not_whole_number_error(self):
        self.refused(days=3.5)

    def test_frame_03_today_invalid_error(self):
        self.refused(today="2026-13-01")

    # Frame 4, batch quantity zero
    def test_frame_04_batch_quantity_zero_single(self):
        store, result = self.run_check("2026-11-01", quantity=0)
        self.assertEqual((result["expiring"], result["expired"]), ([], []))

    def test_frame_05_no_use_by_date_single(self):
        store, result = self.run_check(None)
        self.assertEqual((result["expiring"], result["expired"]), ([], []))

    def test_frame_06_use_by_invalid_error(self):
        self.refused(use_by="soon")

    # Frame 8, passed stock covers batch
    def test_frame_08_passed_stock_covers_batch(self):
        store, result = self.run_check("2026-11-25", quantity=10, stock=15)
        self.assertEqual(result["expired"][0]["batch_id"], "B1")
        self.assertEqual(store.products[MILK].stock_by_warehouse["MAIN"], 5)

    # Frame 9, passed stock less than batch
    def test_frame_09_passed_stock_less_than_batch(self):
        store, result = self.run_check("2026-11-25", quantity=10, stock=4)
        self.assertEqual(result["expired"][0]["batch_id"], "B1")
        self.assertEqual(store.products[MILK].stock_by_warehouse["MAIN"], 0)
        self.assertEqual(store.movements[-1].quantity, 4)

    # Frame 10, today
    def test_frame_10_today(self):
        store, result = self.run_check("2026-11-30")
        self.assertEqual(result["expiring"][0]["days_left"], 0)

    def test_frame_11_within_n(self):
        store, result = self.run_check("2026-12-03")
        self.assertEqual(result["expiring"][0]["days_left"], 3)

    # Frame 12, exactly n
    def test_frame_12_exactly_n(self):
        store, result = self.run_check("2026-12-07")
        self.assertEqual(result["expiring"][0]["days_left"], 7)

    # Frame 13, after n
    def test_frame_13_after_n(self):
        store, result = self.run_check("2026-12-20")
        self.assertEqual((result["expiring"], result["expired"]), ([], []))


class TestCheckExpiryInTransitFrame(unittest.TestCase):

    # Frame 7, batch in transit
    def test_frame_07_batch_in_transit_single(self):
        store = transit_store()
        before = store.batches[0].quantity
        result = check_expiry(store, "2026-11-30", 7)
        self.assertEqual(result["expired"], [])
        self.assertEqual(result["expiring"], [])
        self.assertEqual(store.batches[0].quantity, before)


if __name__ == "__main__":
    unittest.main()
