"""M2 issue_stock - white-box: symbolic execution (10 leaves).

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m2_fixtures import (
    MAIN_QTY, SKU, TODAY, add_expired_batch, add_hold, make_store as m2_store)
from stock_control.movements.issuing import _use_by_order
from stock_control.models import Batch, Product, Warehouse
from stock_control.movements.issuing import issue_stock
from stock_control.store import Store


def make_store():
    store = Store()
    store.warehouses["MAIN"] = Warehouse("MAIN", "Main warehouse")
    store.warehouses["NORTH"] = Warehouse("NORTH", "North warehouse")
    store.products["PIP-0001"] = Product(
        "PIP-0001", "Pipe", "Plumbing", 4.5, quantity=10,
        stock_by_warehouse={"MAIN": 10})
    store.products["TAP-0001"] = Product(
        "TAP-0001", "Tap", "Plumbing", 24.0, quantity=5,
        stock_by_warehouse={"MAIN": 5})
    store.batches = [
        Batch("B0001", "PIP-0001", "MAIN", 4, "2026-11-01", "2026-12-20"),
        Batch("B0002", "PIP-0001", "MAIN", 5, "2026-11-05", "2026-11-20"),
        Batch("B0003", "TAP-0001", "MAIN", 5, "2026-11-02", None),
    ]
    return store


class TestIssueStockSymbolicExecution(unittest.TestCase):

    # Leaf 1, unknown sku, rejected
    def test_leaf_l1_pc_unknown_sku(self):
        with self.assertRaises(KeyError):
            issue_stock(make_store(), "XYZ-9999", 1, "MAIN", "2026-11-11")

    def test_leaf_l2_pc_bad_quantity(self):
        with self.assertRaises(ValueError):
            issue_stock(make_store(), "PIP-0001", 0, "MAIN", "2026-11-11")

    # Leaf 3, unknown warehouse, rejected
    def test_leaf_l3_pc_unknown_warehouse(self):
        with self.assertRaises(ValueError):
            issue_stock(make_store(), "PIP-0001", 1, "EAST", "2026-11-11")

    # Leaf 5, not enough stock, rejected
    def test_leaf_l5_pc_not_enough_stock(self):
        with self.assertRaises(ValueError):
            issue_stock(make_store(), "PIP-0001", 11, "MAIN", "2026-11-11")

    def test_leaf_l6_pc_no_stock(self):
        with self.assertRaises(ValueError):
            issue_stock(make_store(), "PIP-0001", 1, "NORTH", "2026-11-11",
                        True)

    # Leaf 7, all rules hold
    def test_leaf_l7_pc_all_rules_hold(self):
        store = make_store()
        self.assertEqual(
            5, issue_stock(store, "PIP-0001", 5, "MAIN", "2026-11-11"))
        self.assertEqual(0, store.batches[1].quantity)
        self.assertEqual(4, store.batches[0].quantity)

    def test_leaf_l8_pc_needs_unbatched_stock(self):
        store = make_store()
        self.assertEqual(
            10, issue_stock(store, "PIP-0001", 10, "MAIN", "2026-11-11"))
        self.assertIn("no batch:1", store.movements[0].reason)

    def test_leaf_l9_pc_part_order_from_batches(self):
        store = make_store()
        self.assertEqual(
            5, issue_stock(store, "TAP-0001", 8, "MAIN", "2026-11-11", True))
        self.assertEqual(0, store.products["TAP-0001"].quantity)

    # Leaf 10, part order needs unbatched stock
    def test_leaf_l10_pc_part_order_needs_unbatched_stock(self):
        store = make_store()
        self.assertEqual(
            10, issue_stock(store, "PIP-0001", 12, "MAIN", "2026-11-11",
                            True))
        self.assertEqual(0, store.products["PIP-0001"].stock_by_warehouse[
            "MAIN"])


class TestIssueStockSymbolicHoldsAndExpiry(unittest.TestCase):

    # Leaf 4, date not valid, rejected
    def test_leaf_l4_pc_bad_date(self):
        with self.assertRaises(ValueError):
            issue_stock(m2_store(), SKU, 1, "MAIN", None)

    def test_leaf_l5_pc_hold_leaves_too_little(self):
        # PC is HELD=4 & QTY=7 > AVAIL = min(10 - 0, 10 - 4 - 0) = 6
        store = m2_store()
        add_hold(store, 4)
        with self.assertRaises(ValueError):
            issue_stock(store, SKU, 7, "MAIN", TODAY)

    # Leaf 10, EXP_WH=5, STOCK=15, QTY=15 > 10 & PARTIAL, issue 10
    def test_leaf_l10_pc_partial_capped_by_expired(self):
        store = m2_store()
        add_expired_batch(store, 5)
        self.assertEqual(
            issue_stock(store, SKU, 15, "MAIN", TODAY, True), MAIN_QTY)


class TestIssueStockSymbolicOtherWarehouse(unittest.TestCase):

    # Leaf 5, AVAIL = min(10 - 0, 15 - 5 - 5) = 5 & QTY = 6 & !PARTIAL
    def test_leaf_l5_pc_expired_elsewhere(self):
        store = m2_store()
        add_hold(store, 5)
        add_expired_batch(store, 5, warehouse="NORTH")
        with self.assertRaises(ValueError):
            issue_stock(store, "PIP-0001", 6, "MAIN", "2026-11-11")


class TestUseByOrderSymbolic(unittest.TestCase):

    # Leaf L1, no use-by date goes last
    def test_leaf_l1_no_use_by(self):
        batch = Batch("B1", "PIP-0001", "MAIN", 1, "2026-10-01", None)
        self.assertEqual(_use_by_order(batch), (True, "", "2026-10-01"))

    def test_leaf_l2_use_by_given(self):
        batch = Batch("B1", "PIP-0001", "MAIN", 1, "2026-11-05",
                      "2026-11-20")
        self.assertEqual(_use_by_order(batch),
                         (False, "2026-11-20", "2026-11-05"))

    # Earliest use-by first, then earliest arrival, none last
    def test_sort_order(self):
        batches = [
            Batch("B1", "PIP-0001", "MAIN", 1, "2026-10-01", None),
            Batch("B2", "PIP-0001", "MAIN", 1, "2026-11-05", "2026-12-20"),
            Batch("B3", "PIP-0001", "MAIN", 1, "2026-11-09", "2026-11-20"),
            Batch("B4", "PIP-0001", "MAIN", 1, "2026-11-01", "2026-11-20"),
        ]
        order = [b.batch_id for b in sorted(batches, key=_use_by_order)]
        self.assertEqual(order, ["B4", "B3", "B2", "B1"])


if __name__ == "__main__":
    unittest.main()
