"""M2 issue_stock - white-box: path coverage (17 basis paths, V(G) = 17).

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m2_fixtures import (
    MAIN_QTY, OTHER_SKU, SKU, TODAY, UNKNOWN_SKU, add_expired_batch,
    add_hold, make_store, snapshot)
from stock_control.models import Batch
from stock_control.movements.issuing import issue_stock


class TestIssueStockPathCoverage(unittest.TestCase):

    def setUp(self):
        self.store = make_store()
        self.before = snapshot(self.store)

    def assert_path_refused(self, error, message, *args):
        with self.assertRaises(error) as ctx:
            issue_stock(self.store, *args)
        self.assertIn(message, str(ctx.exception))
        self.assertEqual(self.store, self.before)

    def assert_path_issued(self, expected, reason, *args):
        self.assertEqual(issue_stock(self.store, *args), expected)
        self.assertEqual(self.store.movements[-1].reason, reason)

    # Path 1, unknown product
    def test_path_1_unknown_product(self):
        self.assert_path_refused(
            KeyError, "does not exist", UNKNOWN_SKU, 1, "MAIN", TODAY)

    # Path 2, bad quantity
    def test_path_2_bad_quantity(self):
        self.assert_path_refused(
            ValueError, "quantity", SKU, True, "MAIN", TODAY)

    # Path 3, unknown warehouse
    def test_path_3_unknown_warehouse(self):
        self.assert_path_refused(
            ValueError, "warehouse", SKU, 1, "EAST", TODAY)

    def test_path_4_not_enough_stock(self):
        self.assert_path_refused(
            ValueError, "not enough stock", SKU, 20, "MAIN", TODAY)

    def test_path_5_no_stock(self):
        self.assert_path_refused(
            ValueError, "no stock", SKU, 3, "NORTH", TODAY, True)

    # Path 6, success stops early
    def test_path_6_success_stops_early(self):
        self.assert_path_issued(
            3, "issued from B0002:3", SKU, 3, "MAIN", TODAY)

    # Path 6, success uses all batches
    def test_path_6_success_uses_all_batches(self):
        self.assert_path_issued(
            9, "issued from B0002:3, B0001:4, B0003:2",
            SKU, 9, "MAIN", TODAY)

    # Path 7, success no batches
    def test_path_7_success_no_batches(self):
        self.store.batches = []
        self.assert_path_issued(
            4, "issued from no batch:4", SKU, 4, "MAIN", TODAY)

    def test_path_7_success_with_unbatched(self):
        self.assert_path_issued(
            MAIN_QTY, "issued from B0002:3, B0001:4, B0003:2, no batch:1",
            SKU, MAIN_QTY, "MAIN", TODAY)

    def test_path_8_part_order_from_batches(self):
        self.assert_path_issued(
            5, "issued from B0004:5", OTHER_SKU, 8, "MAIN", TODAY, True)

    # Path 9, part order with unbatched
    def test_path_9_part_order_with_unbatched(self):
        self.assert_path_issued(
            MAIN_QTY, "issued from B0002:3, B0001:4, B0003:2, no batch:1",
            SKU, 25, "MAIN", TODAY, True)

    # Path 10, batches of other products or sites are skipped
    def test_path_10_only_other_batches(self):
        self.store.batches = [b for b in self.store.batches
                              if b.sku != SKU or b.warehouse != "MAIN"]
        self.assert_path_issued(2, "issued from no batch:2",
                                SKU, 2, "MAIN", TODAY)

    # Path 11, date not valid
    def test_path_11_bad_date(self):
        self.assert_path_refused(
            ValueError, "date", SKU, 1, "MAIN", "2026-11-31")

    def test_path_12_active_hold_blocks(self):
        add_hold(self.store, MAIN_QTY)
        self.before = snapshot(self.store)
        self.assert_path_refused(
            ValueError, "0 available", SKU, 1, "MAIN", TODAY)

    # Path 13, hold of another status is skipped
    def test_path_13_cancelled_hold_skipped(self):
        add_hold(self.store, MAIN_QTY, status="cancelled")
        self.assert_path_issued(
            3, "issued from B0002:3", SKU, 3, "MAIN", TODAY)

    def test_path_14_expired_batch_skipped(self):
        add_expired_batch(self.store, 2)
        self.assert_path_issued(
            3, "issued from B0002:3", SKU, 3, "MAIN", TODAY)

    # Path 15, expired stock is not counted as free
    def test_path_15_expired_batch_blocks(self):
        add_expired_batch(self.store, 2)
        self.before = snapshot(self.store)
        self.assert_path_refused(
            ValueError, "10 available", SKU, 11, "MAIN", TODAY)


class TestIssueStockPathsOtherWarehouse(unittest.TestCase):

    # Path 16, expired batch in another warehouse is counted for holds
    def test_path_16_expired_in_other_warehouse(self):
        store = make_store()
        add_hold(store, 5)
        add_expired_batch(store, 5, warehouse="NORTH")
        self.assertEqual(
            issue_stock(store, SKU, 20, "MAIN", TODAY, True), 5)

    def test_path_17_good_batch_in_other_warehouse_skipped(self):
        store = make_store()
        store.batches.append(Batch("B0009", SKU, "NORTH", 4, "2026-11-01",
                                   None))
        issue_stock(store, SKU, MAIN_QTY, "MAIN", TODAY)
        self.assertEqual(store.batches[-1].quantity, 4)


class TestIssueStockPathExpiredHere(unittest.TestCase):

    # Path 15 again, the expired batch here is the limit
    def test_path_15_expired_here_is_the_limit(self):
        store = make_store()
        add_expired_batch(store, 5)
        product = store.products[SKU]
        product.quantity += 20
        product.stock_by_warehouse["NORTH"] = 20
        self.assertEqual(
            issue_stock(store, SKU, 30, "MAIN", TODAY, True), 10)


if __name__ == "__main__":
    unittest.main()
