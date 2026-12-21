"""P6 set_stock_levels - white-box: condition testing (Lecture 9).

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


class TestSetStockLevelsConditions(unittest.TestCase):

    # reorder_level < min_level or reorder_level > max_level
    # (A = reorder < min, B = reorder > max)
    # (A, B) = (F, F) -> accepted
    # (T, F) -> rejected
    # (F, T) -> rejected
    # (T, T) cannot happen because max is always bigger than min
    def test_reorder_inside_range_ff(self):
        self.assertIsNone(set_stock_levels(make_store(), "BLT-0001", 2, 8, 5))

    def test_reorder_below_range_tf(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 2, 8, 1)

    def test_reorder_above_range_ft(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 2, 8, 9)

    # max_level <= min_level: (<, =) are the two ways to be true
    # (max < min) -> T, (max == min) -> T, (max > min) -> F
    def test_maximum_below_minimum(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 6, 5, 5)

    def test_maximum_equals_minimum(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 6, 6, 6)

    def test_maximum_above_minimum(self):
        self.assertIsNone(set_stock_levels(make_store(), "BLT-0001", 6, 7, 6))

    # min_level < 0: (-1) -> T, (0) -> F
    def test_minimum_minus_one(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", -1, 7, 3)

    def test_minimum_zero(self):
        self.assertIsNone(set_stock_levels(make_store(), "BLT-0001", 0, 7, 3))

    # quantity < min_level: NUT-0001 has 3 (3 < 4) -> T, (3 < 3) -> F
    def test_stock_below_minimum(self):
        self.assertIsNotNone(
            set_stock_levels(make_store(), "NUT-0001", 4, 7, 5))

    def test_stock_equal_to_minimum(self):
        self.assertIsNone(set_stock_levels(make_store(), "NUT-0001", 3, 7, 5))
