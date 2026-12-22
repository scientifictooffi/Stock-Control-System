"""M3 adjust_stock - white-box: branch coverage.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m3_fixtures import (
    MAIN_QTY, SKU, TODAY, UNKNOWN_SKU, make_store)
from bpt5.test.m3_fixtures import batch_left, batch_store
from stock_control.movements.adjustments import adjust_stock


class TestAdjustStockBranchCoverage(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    # Reject branch product true
    def test_branch_product_true(self):
        with self.assertRaises(KeyError):
            adjust_stock(self.store, UNKNOWN_SKU, -1, "lost", "MAIN", TODAY)

    # Reject branch reason true
    def test_branch_reason_true(self):
        with self.assertRaises(ValueError):
            adjust_stock(self.store, SKU, -1, "theft", "MAIN", TODAY)

    # Reject branch change true
    def test_branch_change_true(self):
        with self.assertRaises(ValueError):
            adjust_stock(self.store, SKU, 2.5, "lost", "MAIN", TODAY)

    def test_branch_warehouse_true(self):
        with self.assertRaises(ValueError):
            adjust_stock(self.store, SKU, -1, "lost", "SOUTH", TODAY)

    def test_branch_below_zero_true(self):
        with self.assertRaises(ValueError):
            adjust_stock(self.store, SKU, -51, "lost", "MAIN", TODAY, "kim")

    # Reject branch approver true
    def test_branch_approver_true(self):
        with self.assertRaises(ValueError):
            adjust_stock(self.store, SKU, -10, "damaged", "MAIN", TODAY,
                         "sam")

    # Branch big change true
    def test_branch_big_change_true(self):
        self.assertEqual(
            adjust_stock(self.store, SKU, -10, "damaged", "MAIN", TODAY,
                         "kim"), MAIN_QTY - 10)

    def test_all_branches_false_success(self):
        self.assertEqual(
            adjust_stock(self.store, SKU, 2, "count error", "MAIN", TODAY),
            MAIN_QTY + 2)
        self.assertEqual(self.store.movements[0].reason, "count error")


class TestAdjustBatchBranches(unittest.TestCase):

    # Write-off True and loop stops early
    def test_write_off_true_stops_early(self):
        store = batch_store()
        adjust_stock(store, SKU, -3, "damaged", "MAIN", TODAY)
        self.assertEqual(batch_left(store), {"B1": 17, "B2": 30})

    def test_write_off_false(self):
        store = batch_store()
        adjust_stock(store, SKU, 3, "count error", "MAIN", TODAY)
        self.assertEqual(batch_left(store), {"B1": 20, "B2": 30})

    # Loop ends after the last batch
    def test_loop_ends_after_last_batch(self):
        store = batch_store()
        store.batches = store.batches[:1]
        adjust_stock(store, SKU, -30, "lost", "MAIN", TODAY, "kim")
        self.assertEqual(batch_left(store), {"B1": 0})


if __name__ == "__main__":
    unittest.main()
