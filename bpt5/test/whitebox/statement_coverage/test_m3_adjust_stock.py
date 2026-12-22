"""M3 adjust_stock - white-box: statement coverage.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m3_fixtures import (
    MAIN_QTY, SKU, TODAY, UNKNOWN_SKU, make_store)
from bpt5.test.m3_fixtures import batch_left, batch_store
from stock_control.movements.adjustments import adjust_stock


class TestAdjustStockStatementCoverage(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    # Statement raise unknown product
    def test_statement_raise_unknown_product(self):
        with self.assertRaises(KeyError):
            adjust_stock(self.store, UNKNOWN_SKU, -1, "lost", "MAIN", TODAY)

    def test_statement_raise_reason(self):
        with self.assertRaises(ValueError):
            adjust_stock(self.store, SKU, -1, "broken", "MAIN", TODAY)

    # Statement raise change
    def test_statement_raise_change(self):
        with self.assertRaises(ValueError):
            adjust_stock(self.store, SKU, 0, "lost", "MAIN", TODAY)

    def test_statement_raise_warehouse(self):
        with self.assertRaises(ValueError):
            adjust_stock(self.store, SKU, -1, "lost", "EAST", TODAY)

    # Statement raise below zero
    def test_statement_raise_below_zero(self):
        with self.assertRaises(ValueError):
            adjust_stock(self.store, SKU, -60, "lost", "MAIN", TODAY)

    def test_statement_raise_needs_approval(self):
        with self.assertRaises(ValueError):
            adjust_stock(self.store, SKU, -20, "lost", "MAIN", TODAY)

    # Statements success path
    def test_statements_success_path(self):
        self.assertEqual(
            adjust_stock(self.store, SKU, -20, "lost", "MAIN", TODAY, "kim"),
            MAIN_QTY - 20)
        self.assertEqual(self.store.movements[0].reason,
                         "lost, approved by kim")


class TestAdjustStatementsBatches(unittest.TestCase):

    # Runs the write-off batch lines, and the stop when nothing is left
    def test_write_off_batch_lines(self):
        store = batch_store()
        adjust_stock(store, SKU, -5, "damaged", "MAIN", TODAY)
        self.assertEqual(batch_left(store), {"B1": 15, "B2": 30})


if __name__ == "__main__":
    unittest.main()
