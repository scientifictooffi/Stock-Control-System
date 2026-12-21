"""P6 set_stock_levels - white-box: statement coverage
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


class TestSetStockLevelsStatements(unittest.TestCase):

    def test_unknown_sku_raises(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "ZZZ-9999", 1, 10, 5)

    def test_negative_minimum_raises(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", -1, 10, 5)

    def test_maximum_not_above_minimum_raises(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 5, 5, 5)

    def test_reorder_outside_range_raises(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 5, 10, 11)

    def test_valid_levels_saved_and_warning_returned(self):
        store = make_store()
        warning = set_stock_levels(store, "NUT-0001", 5, 10, 6)
        self.assertEqual("stock 3 is below the new minimum 5", warning)
        product = store.products["NUT-0001"]
        self.assertEqual((5, 10, 6), (product.min_level, product.max_level,
                                      product.reorder_level))

    def test_valid_levels_saved_without_warning(self):
        store = make_store()
        self.assertIsNone(set_stock_levels(store, "BLT-0001", 2, 10, 6))
        self.assertEqual(2, store.products["BLT-0001"].min_level)
