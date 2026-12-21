"""P6 set_stock_levels - black-box: category partition
(Lab 8, TSLGenerator).

Tools: TSLGenerator (frames), unittest, coverage.py.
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


# frames follow p6_set_stock_levels.tsl, one test per frame
class TestSetStockLevelsCategoryPartition(unittest.TestCase):

    def test_frame_unknown_product(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "ZZZ-9999", 2, 20, 5)

    def test_frame_negative_minimum(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", -2, 20, 5)

    def test_frame_maximum_equal_minimum(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 5, 5, 5)

    def test_frame_maximum_below_minimum(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 8, 3, 5)

    def test_frame_reorder_below_minimum(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 5, 20, 2)

    def test_frame_reorder_above_maximum(self):
        with self.assertRaises(ValueError):
            set_stock_levels(make_store(), "BLT-0001", 5, 20, 30)

    def test_frame_zero_minimum_reorder_at_minimum_stock_ok(self):
        self.assertIsNone(set_stock_levels(make_store(), "BLT-0001", 0, 20, 0))

    def test_frame_zero_minimum_reorder_inside_stock_ok(self):
        self.assertIsNone(set_stock_levels(make_store(), "BLT-0001", 0, 20, 7))

    def test_frame_zero_minimum_reorder_at_maximum_stock_ok(self):
        self.assertIsNone(
            set_stock_levels(make_store(), "BLT-0001", 0, 20, 20))

    def test_frame_positive_minimum_reorder_at_minimum_stock_below(self):
        self.assertIsNotNone(
            set_stock_levels(make_store(), "NUT-0001", 5, 20, 5))

    def test_frame_positive_minimum_reorder_inside_stock_below(self):
        self.assertIsNotNone(
            set_stock_levels(make_store(), "NUT-0001", 5, 20, 9))

    def test_frame_positive_minimum_reorder_at_maximum_stock_below(self):
        self.assertIsNotNone(
            set_stock_levels(make_store(), "NUT-0001", 5, 20, 20))

    def test_frame_positive_minimum_reorder_at_minimum_stock_ok(self):
        self.assertIsNone(set_stock_levels(make_store(), "BLT-0001", 5, 20, 5))

    def test_frame_positive_minimum_reorder_inside_stock_ok(self):
        self.assertIsNone(set_stock_levels(make_store(), "BLT-0001", 5, 20, 9))

    def test_frame_positive_minimum_reorder_at_maximum_stock_ok(self):
        self.assertIsNone(
            set_stock_levels(make_store(), "BLT-0001", 5, 20, 20))
