"""P9 convert_quantity - black-box: boundary value analysis
(Lecture 8, Lab 8).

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


# boundaries: quantity 1 (smallest), box_size 1 (smallest set), 0 (not set),
# and the item counts just under and over a whole box (11, 12, 13)
class TestConvertQuantityBoundaries(unittest.TestCase):

    def test_quantity_just_below_minimum(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 0, "box", "each")

    def test_quantity_minimum_boxes(self):
        self.assertEqual(12, convert("BLT-0001", 1, "box", "each"))

    def test_quantity_just_above_minimum_boxes(self):
        self.assertEqual(24, convert("BLT-0001", 2, "box", "each"))

    def test_quantity_minus_one(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", -1, "each", "each")

    def test_items_one_below_a_box(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 11, "each", "box")

    def test_items_exactly_one_box(self):
        self.assertEqual(1, convert("BLT-0001", 12, "each", "box"))

    def test_items_one_above_a_box(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 13, "each", "box")

    def test_items_one_below_two_boxes(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 23, "each", "box")

    def test_items_exactly_two_boxes(self):
        self.assertEqual(2, convert("BLT-0001", 24, "each", "box"))

    def test_one_item_with_box_size_twelve(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 1, "each", "box")

    def test_box_size_one_items_to_boxes(self):
        self.assertEqual(1, convert("NUT-0001", 1, "each", "box"))

    def test_box_size_one_boxes_to_items(self):
        self.assertEqual(1, convert("NUT-0001", 1, "box", "each"))

    def test_box_size_zero(self):
        with self.assertRaises(ValueError):
            convert("ODD-0001", 1, "each", "box")

    def test_box_size_just_below_one_in_same_unit(self):
        with self.assertRaises(ValueError):
            convert("ODD-0001", 5, "each", "each")

    def test_negative_box_size(self):
        store = make_store()
        store.products["ODD-0001"].box_size = -1
        with self.assertRaises(ValueError):
            convert_quantity(store, "ODD-0001", 1, "box", "each")

    def test_large_quantity(self):
        big = convert("BLT-0001", 10 ** 6, "box", "each")
        self.assertEqual(12000000, big)

    # Lecture 8: random low value for quantity
    def test_random_low_quantity(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", -57, "box", "each")

    # Lecture 8: random mid-range value for quantity
    def test_random_mid_quantity(self):
        self.assertEqual(4200, convert("BLT-0001", 350, "box", "each"))

    # Lecture 8: random high value for quantity
    def test_random_high_quantity(self):
        self.assertEqual(91851852,
                         convert("BLT-0001", 7654321, "box", "each"))

    # Lecture 8: random low value for box_size
    def test_random_low_box_size(self):
        store = make_store()
        store.products["BLT-0001"].box_size = -57
        with self.assertRaises(ValueError):
            convert_quantity(store, "BLT-0001", 2, "box", "each")

    # Lecture 8: random mid-range value for box_size
    def test_random_mid_box_size(self):
        store = make_store()
        store.products["BLT-0001"].box_size = 350
        self.assertEqual(700,
                         convert_quantity(store, "BLT-0001", 2, "box",
                                          "each"))

    # Lecture 8: random high value for box_size
    def test_random_high_box_size(self):
        store = make_store()
        store.products["BLT-0001"].box_size = 7654321
        self.assertEqual(15308642,
                         convert_quantity(store, "BLT-0001", 2, "box",
                                          "each"))
