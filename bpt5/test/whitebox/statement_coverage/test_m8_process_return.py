"""M8 process_return - white-box: statement coverage.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m8_fixtures import (
    UNKNOWN_SKU, give_back, make_store, stock)


class TestProcessReturnStatementCoverage(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    # Statement raise unknown product
    def test_statement_raise_unknown_product(self):
        with self.assertRaises(KeyError):
            give_back(self.store, sku=UNKNOWN_SKU)

    # Statement raise unknown warehouse
    def test_statement_raise_unknown_warehouse(self):
        with self.assertRaises(ValueError):
            give_back(self.store, warehouse="EAST")

    # Statement raise quantity
    def test_statement_raise_quantity(self):
        with self.assertRaises(ValueError):
            give_back(self.store, quantity=0)

    # Statement raise bought
    def test_statement_raise_bought(self):
        with self.assertRaises(ValueError):
            give_back(self.store, sold=0)

    # Statement raise more than bought
    def test_statement_raise_more_than_bought(self):
        with self.assertRaises(ValueError):
            give_back(self.store, quantity=3, sold=2)

    def test_statement_raise_condition(self):
        with self.assertRaises(ValueError):
            give_back(self.store, condition="broken")

    def test_statement_raise_before_sale(self):
        with self.assertRaises(ValueError):
            give_back(self.store, sale_date="2026-12-31")

    def test_statement_raise_after_30_days(self):
        with self.assertRaises(ValueError):
            give_back(self.store, sale_date="2026-10-01")

    def test_statements_good(self):
        self.assertEqual(give_back(self.store).movement_type, "IN")
        self.assertEqual(stock(self.store), 16)

    # Statements damaged
    def test_statements_damaged(self):
        self.assertEqual(give_back(self.store, condition="damaged")
                         .movement_type, "return damaged")


if __name__ == "__main__":
    unittest.main()
