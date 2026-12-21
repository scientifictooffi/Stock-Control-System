"""P6 set_stock_levels - white-box: symbolic execution
(Lecture 11, research).

Tools: unittest, coverage.py; tree and path conditions in docs/research.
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


# Symbolic inputs: SKU, MIN, MAX, REORDER; stored quantity Q.
# Each test solves the path condition of one leaf, see
# docs/research/P6_set_stock_levels.md
class TestSetStockLevelsSymbolic(unittest.TestCase):

    def test_leaf_sku_not_in_store(self):
        # PC: SKU not in PRODUCTS      -> SKU = "NOPE"
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "NOPE", 0, 1, 0)

    def test_leaf_minimum_negative(self):
        # PC: SKU in PRODUCTS and MIN < 0     -> MIN = -1, MAX = 0
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", -1, 0, 0)

    def test_leaf_maximum_not_above_minimum(self):
        # PC: MIN >= 0 and MAX <= MIN         -> MIN = 0, MAX = 0
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 0, 0, 0)

    def test_leaf_reorder_below_minimum(self):
        # PC: MIN >= 0, MAX > MIN, REORDER < MIN     -> 1, 2, 0
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 1, 2, 0)

    def test_leaf_reorder_above_maximum(self):
        # PC: MIN >= 0, MAX > MIN, REORDER > MAX     -> 1, 2, 3
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 1, 2, 3)

    def test_leaf_warning(self):
        # PC: valid levels and Q < MIN (Q = 3)       -> 4, 5, 4
        store = make_store()
        self.assertEqual("stock 3 is below the new minimum 4",
                         set_stock_levels(store, "NUT-0001", 4, 5, 4))

    def test_leaf_no_warning(self):
        # PC: valid levels and Q >= MIN (Q = 10)     -> 10, 11, 10
        store = make_store()
        self.assertIsNone(set_stock_levels(store, "BLT-0001", 10, 11, 10))
        self.assertEqual(11, store.products["BLT-0001"].max_level)
