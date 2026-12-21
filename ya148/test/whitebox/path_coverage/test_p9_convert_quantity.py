"""P9 convert_quantity - white-box: path coverage (Lecture 9, basis paths).

Tools: unittest, coverage.py.
"""
import unittest

from stock_control.models import Product
from stock_control.products.units import convert_quantity
from stock_control.store import Store


def make_store():
    store = Store()
    store.products["BLT-0001"] = Product("BLT-0001", "Bolt", "Hardware",
                                         2.5, 1.0, 100, box_size=12)
    store.products["NUT-0001"] = Product("NUT-0001", "Nut", "Hardware",
                                         1.5, 0.5, 100, box_size=1)
    store.products["ODD-0001"] = Product("ODD-0001", "Odd", "Hardware",
                                         1.0, 0.5, 100, box_size=0)
    return store


def convert(sku, quantity, from_unit, to_unit):
    return convert_quantity(make_store(), sku, quantity, from_unit, to_unit)


# convert_quantity has no loop. Every check ends the call early, so the
# paths are one straight line with 8 exits:
#   D1 true                          -> path 1
#   D1 F, D2 true                    -> path 2
#   D1 F, D2 F, D3 true              -> path 3
#   D1 F, D2 F, D3 F, D4 true        -> path 4
#   ... D4 F, D5 true                -> path 5
#   ... D5 F, D6 true                -> path 6
#   ... D6 F, D7 true                -> path 7
#   ... D6 F, D7 false               -> path 8
class TestConvertQuantityPaths(unittest.TestCase):

    def test_path_1_unknown_product(self):
        with self.assertRaises(ValueError):
            convert("NOPE-0001", 12, "each", "box")

    def test_path_2_box_size_not_set(self):
        with self.assertRaises(ValueError):
            convert("ODD-0001", 12, "each", "box")

    def test_path_3_unknown_unit(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 12, "each", "dozen")

    def test_path_4_bad_quantity(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 1.0, "each", "box")

    def test_path_5_same_unit(self):
        self.assertEqual(12, convert("BLT-0001", 12, "each", "each"))

    def test_path_6_boxes_to_items(self):
        self.assertEqual(144, convert("BLT-0001", 12, "box", "each"))

    def test_path_7_items_to_boxes_not_whole(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 18, "each", "box")

    def test_path_8_items_to_boxes_whole(self):
        self.assertEqual(1, convert("BLT-0001", 12, "each", "box"))
