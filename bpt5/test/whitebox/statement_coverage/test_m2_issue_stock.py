"""M2 issue_stock - white-box: statement coverage.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m2_fixtures import (
    MAIN_QTY, SKU, TODAY, UNKNOWN_SKU, add_expired_batch, add_hold, batch,
    make_store)
from stock_control.movements.issuing import issue_stock


class TestIssueStockStatementCoverage(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    # Statement raise unknown product
    def test_statement_raise_unknown_product(self):
        with self.assertRaises(KeyError):
            issue_stock(self.store, UNKNOWN_SKU, 1, "MAIN", TODAY)

    # Statement raise quantity
    def test_statement_raise_quantity(self):
        with self.assertRaises(ValueError):
            issue_stock(self.store, SKU, 0, "MAIN", TODAY)

    def test_statement_raise_warehouse(self):
        with self.assertRaises(ValueError):
            issue_stock(self.store, SKU, 1, "EAST", TODAY)

    def test_statement_raise_not_enough_stock(self):
        with self.assertRaises(ValueError):
            issue_stock(self.store, SKU, 11, "MAIN", TODAY)

    # Statement raise no stock
    def test_statement_raise_no_stock(self):
        with self.assertRaises(ValueError):
            issue_stock(self.store, SKU, 1, "NORTH", TODAY, True)

    # Statement part order unbatched stock
    def test_statement_part_order_unbatched_stock(self):
        self.assertEqual(
            issue_stock(self.store, SKU, 15, "MAIN", TODAY, True), MAIN_QTY)
        self.assertIn("no batch:1", self.store.movements[0].reason)

    def test_statements_success_path(self):
        self.assertEqual(issue_stock(self.store, SKU, 5, "MAIN", TODAY), 5)
        self.assertEqual(batch(self.store, "B0003").quantity, 2)


class TestIssueStockStatementsHoldsAndExpiry(unittest.TestCase):

    # Runs the hold, expired and bad date lines
    def test_hold_and_expired_lines(self):
        store = make_store()
        add_hold(store, 2)
        expired = add_expired_batch(store, 3)
        self.assertEqual(issue_stock(store, SKU, 8, "MAIN", TODAY), 8)
        self.assertEqual(expired.quantity, 3)

    def test_bad_date_line(self):
        with self.assertRaises(ValueError):
            issue_stock(make_store(), SKU, 1, "MAIN", "2026-02-30")


if __name__ == "__main__":
    unittest.main()
