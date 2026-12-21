"""P6 set_stock_levels - white-box: mutation testing (Lecture 10).

One test per hand-checked mutant in README_p6.md, each test fails when
its mutant is applied. Tools: unittest, mutmut commands in the README.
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


class TestSetStockLevelsMutants(unittest.TestCase):

    # Mutant 1: `product is None` to `is not None`
    def test_m1_missing_product(self):
        store = make_store()
        with self.assertRaisesRegex(ValueError, "does not exist"):
            set_stock_levels(store, "NOP-0000", 1, 10, 5)
        set_stock_levels(store, "BLT-0001", 1, 10, 5)

    # Mutant 2: `min_level < 0` to `min_level <= 0`
    def test_m2_minimum_zero_allowed(self):
        store = make_store()
        set_stock_levels(store, "BLT-0001", 0, 10, 5)
        self.assertEqual(0, store.products["BLT-0001"].min_level)

    # Mutant 3: `max_level <= min_level` to `<`
    def test_m3_maximum_equal_to_minimum(self):
        with self.assertRaisesRegex(ValueError, "bigger than minimum"):
            set_stock_levels(make_store(), "BLT-0001", 5, 5, 5)

    # Mutant 4: `reorder_level < min_level` to `<=`
    def test_m4_reorder_equal_to_minimum(self):
        store = make_store()
        set_stock_levels(store, "BLT-0001", 5, 10, 5)
        self.assertEqual(5, store.products["BLT-0001"].reorder_level)

    # Mutant 5: `reorder_level > max_level` to `>=`
    def test_m5_reorder_equal_to_maximum(self):
        store = make_store()
        set_stock_levels(store, "BLT-0001", 5, 10, 10)
        self.assertEqual(10, store.products["BLT-0001"].reorder_level)

    # Mutant 6: `reorder_level < min_level or reorder_level > max_level`
    # to `and`
    def test_m6_reorder_outside_range(self):
        with self.assertRaisesRegex(ValueError, "between minimum"):
            set_stock_levels(make_store(), "BLT-0001", 5, 10, 3)
        with self.assertRaisesRegex(ValueError, "between minimum"):
            set_stock_levels(make_store(), "BLT-0001", 5, 10, 11)

    # Mutant 7: `product.min_level = min_level` to `= max_level`
    def test_m7_minimum_is_stored(self):
        store = make_store()
        set_stock_levels(store, "BLT-0001", 4, 20, 6)
        self.assertEqual(4, store.products["BLT-0001"].min_level)

    # Mutant 8: `product.max_level = max_level` to `pass`
    def test_m8_maximum_is_stored(self):
        store = make_store()
        set_stock_levels(store, "BLT-0001", 4, 20, 6)
        self.assertEqual(20, store.products["BLT-0001"].max_level)

    # Mutant 9: `product.reorder_level = reorder_level` to `pass`
    def test_m9_reorder_is_stored(self):
        store = make_store()
        set_stock_levels(store, "BLT-0001", 4, 20, 6)
        self.assertEqual(6, store.products["BLT-0001"].reorder_level)

    # Mutant 10: `product.quantity < min_level` to `<=` (warning)
    def test_m10_stock_equal_to_minimum(self):
        self.assertIsNone(set_stock_levels(make_store(), "NUT-0001", 3, 10,
                                           5))

    # Mutant 11: `product.quantity < min_level` to `< max_level`
    def test_m11_stock_above_minimum(self):
        self.assertIsNone(set_stock_levels(make_store(), "BLT-0001", 5, 20,
                                           8))
        message = set_stock_levels(make_store(), "NUT-0001", 5, 20, 8)
        self.assertIn("below the new minimum", message)

    # Mutant 12: `return None` to `return ''`
    def test_m12_no_warning_is_none(self):
        result = set_stock_levels(make_store(), "BLT-0001", 2, 20, 8)
        self.assertIsNone(result)
