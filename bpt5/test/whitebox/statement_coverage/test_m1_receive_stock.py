"""M1 receive_stock - white-box: statement coverage.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m1_fixtures import (
    ACTIVE_SKU, ARCHIVED_SKU, START_QTY, TODAY, UNKNOWN_SKU, make_store)
from bpt5.test.m1_fixtures import ACTIVE_SKU as M1_SKU, make_store as m1_store
from stock_control.movements.receiving import receive_stock


class TestReceiveStockStatementCoverage(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    # Statement raise unknown product
    def test_statement_raise_unknown_product(self):
        with self.assertRaises(KeyError):
            receive_stock(self.store, UNKNOWN_SKU, 5, "MAIN", TODAY)

    def test_statement_raise_not_active(self):
        with self.assertRaises(ValueError):
            receive_stock(self.store, ARCHIVED_SKU, 5, "MAIN", TODAY)

    # Statement raise quantity
    def test_statement_raise_quantity(self):
        with self.assertRaises(ValueError):
            receive_stock(self.store, ACTIVE_SKU, 0, "MAIN", TODAY)

    def test_statement_raise_warehouse(self):
        with self.assertRaises(ValueError):
            receive_stock(self.store, ACTIVE_SKU, 5, "EAST", TODAY)

    # Statement raise date
    def test_statement_raise_date(self):
        with self.assertRaises(ValueError):
            receive_stock(self.store, ACTIVE_SKU, 5, "MAIN", "2026/11/07")

    def test_statement_raise_use_by_past(self):
        with self.assertRaises(ValueError):
            receive_stock(
                self.store, ACTIVE_SKU, 5, "MAIN", TODAY, "2026-11-01")

    # Statements success path
    def test_statements_success_path(self):
        result = receive_stock(
            self.store, ACTIVE_SKU, 5, "NORTH", TODAY, "2026-12-01", "alex")
        self.assertEqual(result, START_QTY + 5)
        self.assertEqual(
            self.store.products[ACTIVE_SKU].stock_by_warehouse["NORTH"], 5)
        self.assertEqual(self.store.batches[0].batch_id, "B0001")
        self.assertEqual(self.store.movements[0].reason, "delivery B0001")


class TestReceiveStatementBatchCost(unittest.TestCase):

    # Runs the batch line with cost and received quantity
    def test_batch_line(self):
        store = m1_store()
        receive_stock(store, M1_SKU, 7, "MAIN", "2026-11-07")
        batch = store.batches[-1]
        self.assertEqual((batch.cost, batch.received_quantity), (6.0, 7))


if __name__ == "__main__":
    unittest.main()
