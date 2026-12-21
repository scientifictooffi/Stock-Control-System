"""P6 set_stock_levels - white-box: concolic testing (Lecture 11, research).

Tools: unittest, coverage.py; iterations in docs/research.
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


class TestSetStockLevelsConcolic(unittest.TestCase):

    def test_iteration_0_seed(self):
        # seed: BLT-0001, 1, 10, 5 follows the happy path, no warning
        store = make_store()
        self.assertIsNone(set_stock_levels(store, "BLT-0001", 1, 10, 5))
        product = store.products["BLT-0001"]
        self.assertEqual((1, 10, 5), (product.min_level, product.max_level,
                                      product.reorder_level))

    def test_iteration_1_negate_last_decision(self):
        # Q < MIN: raise MIN above the stored quantity 10
        self.assertEqual("stock 10 is below the new minimum 11",
                         set_stock_levels(make_store(), "BLT-0001", 11, 20,
                                          15))

    def test_iteration_2_negate_reorder_above_max(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 1, 10, 11)

    def test_iteration_3_negate_reorder_below_min(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 1, 10, 0)

    def test_iteration_4_negate_max_above_min(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 1, 1, 1)

    def test_iteration_5_negate_min_not_negative(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", -1, 10, 5)

    def test_iteration_6_negate_product_exists(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "NOPE", 1, 10, 5)
