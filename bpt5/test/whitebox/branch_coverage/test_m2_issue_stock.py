"""M2 issue_stock - white-box: branch coverage.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m2_fixtures import (
    MAIN_QTY, SKU, TODAY, UNKNOWN_SKU, add_expired_batch, add_hold, batch,
    make_store)
from stock_control.models import Batch
from stock_control.movements.issuing import issue_stock


class TestIssueStockBranchCoverage(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    # Reject branch product true
    def test_branch_product_true(self):
        with self.assertRaises(KeyError):
            issue_stock(self.store, UNKNOWN_SKU, 1, "MAIN", TODAY)

    # Reject branch quantity true
    def test_branch_quantity_true(self):
        with self.assertRaises(ValueError):
            issue_stock(self.store, SKU, -1, "MAIN", TODAY)

    # Reject branch warehouse true
    def test_branch_warehouse_true(self):
        with self.assertRaises(ValueError):
            issue_stock(self.store, SKU, 1, "SOUTH", TODAY)

    def test_branch_not_enough_stock_true(self):
        with self.assertRaises(ValueError):
            issue_stock(self.store, SKU, 11, "MAIN", TODAY)

    def test_branch_no_stock_true(self):
        with self.assertRaises(ValueError):
            issue_stock(self.store, SKU, 1, "NORTH", TODAY, True)

    def test_branch_unbatched_stock_true(self):
        self.assertEqual(
            issue_stock(self.store, SKU, 12, "MAIN", TODAY, True), MAIN_QTY)
        self.assertEqual(self.store.products[SKU].quantity, 0)

    # Branch enough taken true
    def test_branch_enough_taken_true(self):
        self.assertEqual(issue_stock(self.store, SKU, 5, "MAIN", TODAY), 5)
        self.assertEqual(batch(self.store, "B0001").quantity, 2)

    # All branches false success
    def test_all_branches_false_success(self):
        self.assertEqual(issue_stock(self.store, SKU, 9, "MAIN", TODAY), 9)
        self.assertEqual(batch(self.store, "B0003").quantity, 0)

    def test_branch_no_batches(self):
        self.store.batches = []
        self.assertEqual(issue_stock(self.store, SKU, 2, "MAIN", TODAY), 2)
        self.assertEqual(self.store.movements[0].reason,
                         "issued from no batch:2")


class TestIssueStockBranchesHoldsAndExpiry(unittest.TestCase):
    def setUp(self):
        self.store = make_store()

    # Hold counted (True) and hold ignored (False)
    def test_hold_branch_true_and_false(self):
        add_hold(self.store, 3)
        add_hold(self.store, 5, status="cancelled")
        self.assertEqual(
            issue_stock(self.store, SKU, 20, "MAIN", TODAY, True), 7)

    def test_expired_branch_true(self):
        expired = add_expired_batch(self.store, 2)
        self.assertEqual(issue_stock(self.store, SKU, 3, "MAIN", TODAY), 3)
        self.assertEqual(expired.quantity, 2)


class TestIssueStockBranchesOtherWarehouse(unittest.TestCase):

    # Expired here False and good batch here False
    def test_other_warehouse_branches_false(self):
        store = make_store()
        add_hold(store, 5)
        add_expired_batch(store, 5, warehouse="NORTH")
        store.batches.append(Batch("B0009", SKU, "NORTH", 4, "2026-11-01",
                                   None))
        self.assertEqual(
            issue_stock(store, SKU, 20, "MAIN", TODAY, True), 5)


if __name__ == "__main__":
    unittest.main()
