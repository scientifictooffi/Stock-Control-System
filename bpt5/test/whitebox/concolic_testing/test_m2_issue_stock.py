"""M2 issue_stock - white-box: concolic testing (13 iterations).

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


class TestIssueStockConcolic(unittest.TestCase):

    # Iteration 0, seed input success
    def test_iteration_0_seed_input_success(self):
        self.assertEqual(
            5, issue_stock(make_store(), "PIP-0001", 5, "MAIN", "2026-11-11"))

    # Iteration 1, negate D13 needs unbatched stock
    def test_iteration_1_negate_d13_needs_unbatched_stock(self):
        store = make_store()
        self.assertEqual(
            10, issue_stock(store, "PIP-0001", 10, "MAIN", "2026-11-11"))
        self.assertIn("no batch:1", store.movements[0].reason)

    def test_iteration_2_negate_d8_not_enough_stock(self):
        with self.assertRaises(ValueError):
            issue_stock(make_store(), "PIP-0001", 11, "MAIN", "2026-11-11")

    # Iteration 3, negate D9 part order
    def test_iteration_3_negate_d9_part_order(self):
        self.assertEqual(
            10, issue_stock(make_store(), "PIP-0001", 11, "MAIN",
                            "2026-11-11", True))

    def test_iteration_4_negate_d13_part_order_from_batches(self):
        self.assertEqual(
            5, issue_stock(make_store(), "TAP-0001", 8, "MAIN", "2026-11-11",
                           True))

    def test_iteration_5_negate_d10_no_stock(self):
        with self.assertRaises(ValueError):
            issue_stock(make_store(), "TAP-0001", 8, "NORTH", "2026-11-11",
                        True)

    # Reject iteration 6, negate D3 warehouse
    def test_iteration_6_negate_d3_warehouse(self):
        with self.assertRaises(ValueError):
            issue_stock(make_store(), "TAP-0001", 8, "EAST", "2026-11-11",
                        True)

    # Reject iteration 7, negate D2 quantity
    def test_iteration_7_negate_d2_quantity(self):
        with self.assertRaises(ValueError):
            issue_stock(make_store(), "TAP-0001", 0, "EAST", "2026-11-11",
                        True)

    def test_iteration_8_negate_d1_product(self):
        with self.assertRaises(KeyError):
            issue_stock(make_store(), "XYZ-9999", 0, "EAST", "2026-11-11",
                        True)


class TestIssueStockConcolicHoldsAndExpiry(unittest.TestCase):

    # Iteration 9, negate D5 so one active hold of 10
    def test_iteration_9_negate_d5_active_hold(self):
        store = m2_store()
        add_hold(store, MAIN_QTY)
        with self.assertRaises(ValueError):
            issue_stock(store, SKU, 5, "MAIN", TODAY)

    def test_iteration_10_negate_d7_expired_batch(self):
        store = m2_store()
        expired = add_expired_batch(store, 4)
        self.assertEqual(issue_stock(store, SKU, 5, "MAIN", TODAY), 5)
        self.assertEqual(expired.quantity, 4)

    # Iteration 11, negate D4 so the date is not valid
    def test_iteration_11_negate_d4_bad_date(self):
        with self.assertRaises(ValueError):
            issue_stock(m2_store(), SKU, 5, "MAIN", "2026-13-01")


class TestIssueStockConcolicOtherWarehouse(unittest.TestCase):

    # Iteration 12, negate D7a so the expired batch is not in WH
    def test_iteration_12_negate_d7a_expired_elsewhere(self):
        store = m2_store()
        add_hold(store, 5)
        add_expired_batch(store, 5, warehouse="NORTH")
        self.assertEqual(
            issue_stock(store, "PIP-0001", 9, "MAIN", "2026-11-11", True), 5)


class TestUseByOrderConcolic(unittest.TestCase):

    # Iteration 0, seed input with a use-by date
    def test_iteration_0_seed(self):
        batch = Batch("B1", "PIP-0001", "MAIN", 1, "2026-11-05",
                      "2026-11-20")
        self.assertEqual(_use_by_order(batch)[0], False)

    def test_iteration_1_negate_d1_no_use_by(self):
        batch = Batch("B1", "PIP-0001", "MAIN", 1, "2026-11-05", None)
        self.assertEqual(_use_by_order(batch)[0], True)


if __name__ == "__main__":
    unittest.main()
