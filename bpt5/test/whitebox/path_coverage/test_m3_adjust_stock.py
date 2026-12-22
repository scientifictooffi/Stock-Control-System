"""M3 adjust_stock - white-box: path coverage (12 basis paths, V(G) = 12).

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m3_fixtures import (
    DEAR_SKU, MAIN_QTY, SKU, TODAY, UNKNOWN_SKU, make_store, snapshot)
from bpt5.test.m3_fixtures import batch_left, batch_store
from stock_control.movements.adjustments import adjust_stock


class TestAdjustStockPathCoverage(unittest.TestCase):

    def setUp(self):
        self.store = make_store()
        self.before = snapshot(self.store)

    def assert_path_refused(self, error, message, *args):
        with self.assertRaises(error) as ctx:
            adjust_stock(self.store, *args)
        self.assertIn(message, str(ctx.exception))
        self.assertEqual(self.store, self.before)

    def assert_path_adjusted(self, expected, *args):
        self.assertEqual(adjust_stock(self.store, *args), expected)
        self.assertEqual(len(self.store.movements), 1)

    def test_path_1_unknown_product(self):
        self.assert_path_refused(
            KeyError, "does not exist", UNKNOWN_SKU, -1, "lost", "MAIN",
            TODAY)

    def test_path_2_invalid_reason(self):
        self.assert_path_refused(
            ValueError, "reason", SKU, -1, "missing", "MAIN", TODAY)

    # Path 3, invalid change
    def test_path_3_invalid_change(self):
        self.assert_path_refused(
            ValueError, "change", SKU, True, "lost", "MAIN", TODAY)

    def test_path_4_unknown_warehouse(self):
        self.assert_path_refused(
            ValueError, "warehouse", SKU, -1, "lost", "EAST", TODAY)

    # Path 5, below zero
    def test_path_5_below_zero(self):
        self.assert_path_refused(
            ValueError, "below 0", SKU, -1, "lost", "NORTH", TODAY, "kim")

    # Path 6, success
    def test_path_6_success(self):
        self.assert_path_adjusted(
            MAIN_QTY - 3, SKU, -3, "damaged", "MAIN", TODAY)

    # Path 7, not approved
    def test_path_7_not_approved(self):
        self.assert_path_refused(
            ValueError, "manager approval", DEAR_SKU, -3, "damaged", "MAIN",
            TODAY, "lee")

    # Path 8, success approved
    def test_path_8_success_approved(self):
        self.assert_path_adjusted(
            97, DEAR_SKU, -3, "damaged", "MAIN", TODAY, "kim")

    # Path 9, small change with an approver named in the note
    def test_path_9_small_change_with_approver(self):
        self.assert_path_adjusted(
            MAIN_QTY - 3, SKU, -3, "damaged", "MAIN", TODAY, "kim")
        self.assertEqual(self.store.movements[-1].reason,
                         "damaged, approved by kim")


class TestAdjustBatchPaths(unittest.TestCase):

    # Path 10, write-off with no batches
    def test_path_10_write_off_no_batches(self):
        store = make_store()
        adjust_stock(store, SKU, -3, "damaged", "MAIN", TODAY)
        self.assertEqual(store.batches, [])

    def test_path_11_write_off_stops_after_first_batch(self):
        store = batch_store()
        adjust_stock(store, SKU, -4, "damaged", "MAIN", TODAY)
        self.assertEqual(batch_left(store), {"B1": 16, "B2": 30})

    # Path 12, write-off uses every batch
    def test_path_12_write_off_uses_all_batches(self):
        store = batch_store()
        adjust_stock(store, SKU, -MAIN_QTY, "lost", "MAIN", TODAY, "kim")
        self.assertEqual(batch_left(store), {"B1": 0, "B2": 0})


if __name__ == "__main__":
    unittest.main()
