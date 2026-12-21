"""P6 set_stock_levels - black-box: equivalence partitioning
(Lecture 8, Lab 8).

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


def levels_of(store, sku):
    product = store.products[sku]
    return (product.min_level, product.max_level, product.reorder_level)


class TestSetStockLevelsEquivalencePartitioning(unittest.TestCase):

    def test_valid_levels_are_saved(self):
        store = make_store()
        self.assertIsNone(set_stock_levels(store, "BLT-0001", 2, 20, 5))
        self.assertEqual((2, 20, 5), levels_of(store, "BLT-0001"))

    def test_unknown_sku_rejected(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "ZZZ-9999", 2, 20, 5)

    def test_negative_minimum_rejected(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", -4, 20, 5)

    def test_maximum_below_minimum_rejected(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 10, 4, 5)

    def test_reorder_below_minimum_rejected(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 5, 20, 1)

    def test_reorder_above_maximum_rejected(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 5, 20, 40)

    def test_stock_below_minimum_gives_warning(self):
        warning = set_stock_levels(make_store(), "NUT-0001", 5, 20, 8)
        self.assertIn("below", warning)

    def test_stock_above_minimum_gives_no_warning(self):
        self.assertIsNone(set_stock_levels(make_store(), "BLT-0001", 5, 20, 8))

    def test_rejected_levels_do_not_change_product(self):
        store = make_store()
        with self.assertRaises(ValueError):
            set_stock_levels(store, "BLT-0001", 5, 20, 40)
        self.assertEqual((0, 0, 0), levels_of(store, "BLT-0001"))
