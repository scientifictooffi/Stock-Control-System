"""R4 value_inventory - black-box: boundary value analysis.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r4_fixtures import make_store
from stock_control.models import Product
from stock_control.reporting.valuation import value_inventory
from stock_control.store import Store


class TestValueInventoryBoundaryValues(unittest.TestCase):

    # stock -1 and 0 -> 0
    def test_stock_minus_1_and_0(self):
        for quantity in (-1, 0):
            with self.subTest(quantity=quantity):
                self.assertEqual(0, value_inventory(make_store(quantity))
                                 ["total"])

    # stock 1 -> 5
    def test_stock_1(self):
        self.assertEqual(5.0, value_inventory(make_store(1))["total"])

    # 0 products -> empty, total 0
    def test_no_products(self):
        result = value_inventory(Store())
        self.assertEqual([], result["lines"])
        self.assertEqual(0, result["total"])

    # 1 product -> 5, 2 products -> 13
    def test_one_and_two_products(self):
        store = make_store(1, 5.0)
        self.assertEqual(5.0, value_inventory(store)["total"])
        store.products["TLS-0002"] = Product("TLS-0002", "Saw", "Tools", 20.0,
                                             cost=8.0, quantity=1)
        self.assertEqual(13.0, value_inventory(store)["total"])


if __name__ == "__main__":
    unittest.main()
