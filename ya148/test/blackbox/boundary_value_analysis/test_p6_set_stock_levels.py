"""P6 set_stock_levels - black-box: boundary value analysis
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


class TestSetStockLevelsBoundaries(unittest.TestCase):

    def test_minimum_just_below_zero(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", -1, 10, 5)

    def test_minimum_exactly_zero(self):
        self.assertIsNone(set_stock_levels(make_store(), "BLT-0001", 0, 10, 5))

    def test_minimum_just_above_zero(self):
        self.assertIsNone(set_stock_levels(make_store(), "BLT-0001", 1, 10, 5))

    def test_maximum_one_below_minimum(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 5, 4, 5)

    def test_maximum_equal_to_minimum(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 5, 5, 5)

    def test_maximum_one_above_minimum(self):
        store = make_store()
        set_stock_levels(store, "BLT-0001", 5, 6, 5)
        self.assertEqual(6, store.products["BLT-0001"].max_level)

    def test_reorder_one_below_minimum(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 5, 20, 4)

    def test_reorder_equal_to_minimum(self):
        self.assertIsNone(set_stock_levels(make_store(), "BLT-0001", 5, 20, 5))

    def test_reorder_equal_to_maximum(self):
        self.assertIsNone(
            set_stock_levels(make_store(), "BLT-0001", 5, 20, 20))

    def test_reorder_one_above_maximum(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 5, 20, 21)

    def test_stock_one_below_minimum_warns(self):
        # NUT-0001 holds 3
        self.assertIsNotNone(
            set_stock_levels(make_store(), "NUT-0001", 4, 20, 5))

    def test_stock_equal_to_minimum_does_not_warn(self):
        self.assertIsNone(set_stock_levels(make_store(), "NUT-0001", 3, 20, 5))

    def test_stock_one_above_minimum_does_not_warn(self):
        self.assertIsNone(set_stock_levels(make_store(), "NUT-0001", 2, 20, 5))

    # Lecture 8: random low value for min_level
    def test_random_low_min_level(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", -57, 1000, 500)

    # Lecture 8: random mid-range value for min_level
    def test_random_mid_min_level(self):
        store = make_store()
        set_stock_levels(store, "BLT-0001", 350, 1000, 500)
        self.assertEqual(350, store.products["BLT-0001"].min_level)

    # Lecture 8: random high value for min_level
    def test_random_high_min_level(self):
        store = make_store()
        set_stock_levels(store, "BLT-0001", 7654321, 9000000, 8000000)
        self.assertEqual(7654321, store.products["BLT-0001"].min_level)

    # Lecture 8: random low value for max_level
    def test_random_low_max_level(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 5, -57, 5)

    # Lecture 8: random mid-range value for max_level
    def test_random_mid_max_level(self):
        store = make_store()
        set_stock_levels(store, "BLT-0001", 5, 350, 100)
        self.assertEqual(350, store.products["BLT-0001"].max_level)

    # Lecture 8: random high value for max_level
    def test_random_high_max_level(self):
        store = make_store()
        set_stock_levels(store, "BLT-0001", 5, 7654321, 100)
        self.assertEqual(7654321, store.products["BLT-0001"].max_level)

    # Lecture 8: random low value for reorder_level
    def test_random_low_reorder_level(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 5, 400, -57)

    # Lecture 8: random mid-range value for reorder_level
    def test_random_mid_reorder_level(self):
        store = make_store()
        set_stock_levels(store, "BLT-0001", 5, 400, 123)
        self.assertEqual(123, store.products["BLT-0001"].reorder_level)

    # Lecture 8: random high value for reorder_level
    def test_random_high_reorder_level(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 5, 400, 7654321)
