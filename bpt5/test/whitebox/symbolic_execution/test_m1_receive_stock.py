"""M1 receive_stock - white-box: symbolic execution (9 leaves).

Tools: unittest, coverage.py.
"""
import unittest
from datetime import date
from bpt5.test.m1_fixtures import ACTIVE_SKU as M1_SKU, make_store as m1_store
from stock_control.movements.receiving import _parse_date
from stock_control.models import Product, Warehouse
from stock_control.movements.receiving import receive_stock
from stock_control.store import Store


def make_store():
    store = Store()
    store.warehouses["MAIN"] = Warehouse("MAIN", "Main warehouse")
    store.products["PIP-0001"] = Product("PIP-0001", "Pipe", "Plumbing", 4.5)
    store.products["OLD-0001"] = Product("OLD-0001", "Old tap", "Plumbing",
                                         2.0, status="archived")
    return store


class TestReceiveStockSymbolicExecution(unittest.TestCase):

    def test_leaf_l1_pc_unknown_sku(self):
        with self.assertRaises(KeyError):
            receive_stock(make_store(), "TAP-0001", 5, "MAIN", "2026-11-07")

    def test_leaf_l2_pc_not_active(self):
        with self.assertRaises(ValueError):
            receive_stock(make_store(), "OLD-0001", 5, "MAIN", "2026-11-07")

    # Leaf 3, bad quantity, rejected
    def test_leaf_l3_pc_bad_quantity(self):
        with self.assertRaises(ValueError):
            receive_stock(make_store(), "PIP-0001", 0, "MAIN", "2026-11-07")

    def test_leaf_l4_pc_unknown_warehouse(self):
        with self.assertRaises(ValueError):
            receive_stock(make_store(), "PIP-0001", 5, "EAST", "2026-11-07")

    def test_leaf_l5_pc_bad_date(self):
        with self.assertRaises(ValueError):
            receive_stock(make_store(), "PIP-0001", 5, "MAIN", "2026-02-30")

    # Leaf 6, no use by
    def test_leaf_l6_pc_no_use_by(self):
        store = make_store()
        total = receive_stock(store, "PIP-0001", 5, "MAIN", "2026-11-07")
        self.assertEqual(5, total)
        self.assertEqual(5, store.products["PIP-0001"].stock_by_warehouse[
            "MAIN"])

    # Leaf 7, bad use by, rejected
    def test_leaf_l7_pc_bad_use_by(self):
        with self.assertRaises(ValueError):
            receive_stock(make_store(), "PIP-0001", 5, "MAIN", "2026-11-07",
                          "2026-13-01")

    # Leaf 8, use by before date, rejected
    def test_leaf_l8_pc_use_by_before_date(self):
        with self.assertRaises(ValueError):
            receive_stock(make_store(), "PIP-0001", 5, "MAIN", "2026-11-07",
                          "2026-11-06")

    # Leaf 9, all rules hold
    def test_leaf_l9_pc_all_rules_hold(self):
        store = make_store()
        total = receive_stock(store, "PIP-0001", 5, "MAIN", "2026-11-07",
                              "2026-11-07")
        self.assertEqual(5, total)
        self.assertEqual("2026-11-07", store.batches[0].use_by_date)


class TestParseDateSymbolic(unittest.TestCase):

    # Leaf L1, V is not text so fromisoformat raises TypeError
    def test_leaf_l1_not_text(self):
        with self.assertRaises(ValueError):
            _parse_date(None, "date")

    def test_leaf_l1_not_a_real_date(self):
        with self.assertRaises(ValueError):
            _parse_date("2026-02-30", "date")

    # Leaf L2, a date that is not written as YYYY-MM-DD
    def test_leaf_l2_not_yyyy_mm_dd(self):
        with self.assertRaises(ValueError):
            _parse_date("20261107", "date")

    # Leaf L3, a real date in YYYY-MM-DD
    def test_leaf_l3_valid(self):
        self.assertEqual(_parse_date("2026-11-07", "date"),
                         date(2026, 11, 7))


class TestReceiveSymbolicBatchCost(unittest.TestCase):

    # Leaf L6, the new batch has cost C and received quantity QTY
    def test_leaf_l6_batch_cost(self):
        store = m1_store()
        receive_stock(store, M1_SKU, 5, "MAIN", "2026-11-07")
        batch = store.batches[-1]
        self.assertEqual((batch.cost, batch.received_quantity), (6.0, 5))


if __name__ == "__main__":
    unittest.main()
