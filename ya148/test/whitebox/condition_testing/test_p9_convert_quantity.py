"""P9 convert_quantity - white-box: condition testing (Lecture 9).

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


class TestConvertQuantityConditions(unittest.TestCase):

    # sku not in store.products
    # (T) sku is unknown -> ValueError
    # (F) sku is in the store
    def test_sku_unknown_true(self):
        with self.assertRaises(ValueError):
            convert("NOPE-0001", 1, "box", "each")

    def test_sku_unknown_false(self):
        self.assertEqual(12, convert("BLT-0001", 1, "box", "each"))

    # box_size < 1
    # (T) box_size 0  -> ValueError
    # (T) box_size -3 -> ValueError
    # (F) box_size 1  -> goes on
    def test_box_size_zero_true(self):
        with self.assertRaises(ValueError):
            convert("ODD-0001", 1, "box", "each")

    def test_box_size_negative_true(self):
        store = make_store()
        store.products["ODD-0001"].box_size = -3
        with self.assertRaises(ValueError):
            convert_quantity(store, "ODD-0001", 1, "box", "each")

    def test_box_size_one_false(self):
        self.assertEqual(1, convert("NUT-0001", 1, "box", "each"))

    # from_unit not in UNITS or to_unit not in UNITS
    # (A = from unit unknown, B = to unit unknown)
    #   A  B | A or B
    #   F  F | F  -> converts
    #   T  F | T  -> ValueError
    #   F  T | T  -> ValueError
    #   T  T | T  -> ValueError (A decides, B is not looked at)
    def test_units_a_false_b_false(self):
        self.assertEqual(24, convert("BLT-0001", 2, "box", "each"))

    def test_units_a_true_b_false(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 2, "case", "each")

    def test_units_a_false_b_true(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 2, "box", "case")

    def test_units_a_true_b_true(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 2, "case", "case")

    # not isinstance(quantity, int) or quantity < 1
    # (A = not an int, B = quantity < 1)
    #   A  B | A or B
    #   F  F | F  -> converts
    #   T  - | T  -> ValueError (B is not looked at)
    #   F  T | T  -> ValueError
    def test_quantity_a_false_b_false(self):
        self.assertEqual(12, convert("BLT-0001", 1, "box", "each"))

    def test_quantity_a_true(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 2.0, "box", "each")

    def test_quantity_a_false_b_true(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 0, "box", "each")

    # from_unit == to_unit
    # (T) same -> quantity back, even if it is not a multiple of box_size
    # (F) different -> converted
    def test_same_unit_true(self):
        self.assertEqual(5, convert("BLT-0001", 5, "each", "each"))

    def test_same_unit_false(self):
        self.assertEqual(60, convert("BLT-0001", 5, "box", "each"))

    # from_unit == "box"
    # (T) box to each (F) each to box
    def test_from_box_true(self):
        self.assertEqual(36, convert("BLT-0001", 3, "box", "each"))

    def test_from_box_false(self):
        self.assertEqual(3, convert("BLT-0001", 36, "each", "box"))

    # quantity % box_size != 0
    # (T) 37 % 12 = 1 -> ValueError
    # (F) 36 % 12 = 0 -> 3 boxes
    def test_remainder_true(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 37, "each", "box")

    def test_remainder_false(self):
        self.assertEqual(3, convert("BLT-0001", 36, "each", "box"))
