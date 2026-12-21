"""P6 set_stock_levels - white-box: branch coverage
(Lecture 10, coverage.py).

Tools: unittest, coverage.py.
"""
import unittest

from stock_control.models import Product
from stock_control.products.levels import set_stock_levels
from stock_control.store import Store


def make_store():
    store = Store()
    store.products["BLT-0001"] = Product("BLT-0001", "Bolt", "Hardware",
                                         0.5, 0.2, 10)
    store.products["NUT-0001"] = Product("NUT-0001", "Nut", "Hardware",
                                         0.3, 0.1, 3)
    return store


class TestSetStockLevelsBranches(unittest.TestCase):

    # decision 1: product is None
    def test_product_missing_true(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "NOPE", 1, 10, 5)

    def test_product_missing_false(self):
        # stock 10 is not below the minimum, so no warning comes back
        self.assertIsNone(set_stock_levels(make_store(), "BLT-0001", 1, 10, 5))

    # decision 2: min_level < 0
    def test_minimum_negative_true(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", -5, 10, 5)

    def test_minimum_negative_false(self):
        # stock 10 is not below the minimum, so no warning comes back
        self.assertIsNone(set_stock_levels(make_store(), "BLT-0001", 0, 10, 5))

    # decision 3: max_level <= min_level
    def test_maximum_too_small_true(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 5, 2, 5)

    def test_maximum_too_small_false(self):
        # stock 10 is not below the minimum, so no warning comes back
        self.assertIsNone(set_stock_levels(make_store(), "BLT-0001", 5, 6, 5))

    # decision 4: reorder < min or reorder > max
    def test_reorder_out_of_range_true_below(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 5, 10, 0)

    def test_reorder_out_of_range_true_above(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 5, 10, 50)

    def test_reorder_out_of_range_false(self):
        # stock 10 is not below the minimum, so no warning comes back
        self.assertIsNone(set_stock_levels(make_store(), "BLT-0001", 5, 10, 7))

    # decision 5: quantity < min_level
    def test_stock_below_minimum_true(self):
        self.assertIsNotNone(
            set_stock_levels(make_store(), "NUT-0001", 4, 10, 7))

    def test_stock_below_minimum_false(self):
        self.assertIsNone(set_stock_levels(make_store(), "NUT-0001", 3, 10, 7))
