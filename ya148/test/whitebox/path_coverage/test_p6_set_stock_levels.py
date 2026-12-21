"""P6 set_stock_levels - white-box: path coverage (Lecture 9, basis paths).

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


# The function has 7 paths, the checks run one after the other
# and every failed check ends the path.
class TestSetStockLevelsPaths(unittest.TestCase):

    def check_unchanged(self, store, sku):
        product = store.products[sku]
        self.assertEqual((0, 0, 0), (product.min_level, product.max_level,
                                     product.reorder_level))

    def test_path_missing_product(self):
        with self.assertRaises(ValueError) as ctx:
            set_stock_levels(make_store(), "NOPE", 1, 10, 5)
        self.assertIn("NOPE", str(ctx.exception))

    def test_path_negative_minimum(self):
        store = make_store()
        with self.assertRaises(ValueError):
            set_stock_levels(store, "BLT-0001", -1, 10, 5)
        self.check_unchanged(store, "BLT-0001")

    def test_path_maximum_not_bigger(self):
        store = make_store()
        with self.assertRaises(ValueError):
            set_stock_levels(store, "BLT-0001", 4, 4, 4)
        self.check_unchanged(store, "BLT-0001")

    def test_path_reorder_below_minimum(self):
        store = make_store()
        with self.assertRaises(ValueError):
            set_stock_levels(store, "BLT-0001", 4, 9, 3)
        self.check_unchanged(store, "BLT-0001")

    def test_path_reorder_above_maximum(self):
        store = make_store()
        with self.assertRaises(ValueError):
            set_stock_levels(store, "BLT-0001", 4, 9, 10)
        self.check_unchanged(store, "BLT-0001")

    def test_path_saved_with_warning(self):
        store = make_store()
        self.assertIsNotNone(set_stock_levels(store, "NUT-0001", 4, 9, 5))
        self.assertEqual(9, store.products["NUT-0001"].max_level)

    def test_path_saved_no_warning(self):
        store = make_store()
        self.assertIsNone(set_stock_levels(store, "BLT-0001", 4, 9, 5))
        self.assertEqual(9, store.products["BLT-0001"].max_level)
