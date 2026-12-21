"""P9 convert_quantity - white-box: mutation testing (Lecture 10).

One test per hand-checked mutant in README_p9.md, each test fails when
its mutant is applied. Tools: unittest, mutmut commands in the README.
"""
import unittest

from stock_control.models import Product
from stock_control.products.units import convert_quantity
from stock_control.store import Store


def make_store():
    store = Store()
    store.products["BLT-0001"] = Product("BLT-0001", "Bolt", "Hardware",
                                         2.5, 1.0, 100, box_size=12)
    store.products["ODD-0001"] = Product("ODD-0001", "Odd", "Hardware",
                                         1.0, 0.5, 100, box_size=0)
    return store


def convert(sku, quantity, from_unit, to_unit):
    return convert_quantity(make_store(), sku, quantity, from_unit, to_unit)


class TestConvertQuantityMutants(unittest.TestCase):

    # Mutant 1: `sku not in store.products` to `sku in store.products`
    def test_m1_unknown_product(self):
        with self.assertRaisesRegex(ValueError, "unknown product"):
            convert("NOP-0000", 1, "each", "box")
        self.assertEqual(12, convert("BLT-0001", 1, "box", "each"))

    # Mutant 2: `box_size < 1` to `box_size < 0`
    def test_m2_box_size_zero(self):
        with self.assertRaisesRegex(ValueError, "box size"):
            convert("ODD-0001", 1, "box", "each")

    # Mutant 3: `from_unit not in UNITS or to_unit not in UNITS` to `and`
    def test_m3_one_unit_unknown(self):
        with self.assertRaisesRegex(ValueError, "unknown unit"):
            convert("BLT-0001", 12, "pallet", "each")
        with self.assertRaisesRegex(ValueError, "unknown unit"):
            convert("BLT-0001", 12, "each", "pallet")

    # Mutant 4: `quantity < 1` to `quantity < 0`
    def test_m4_quantity_zero(self):
        with self.assertRaisesRegex(ValueError, "whole number"):
            convert("BLT-0001", 0, "box", "each")

    # Mutant 5: `quantity * box_size` to `quantity + box_size`
    def test_m5_boxes_to_items(self):
        self.assertEqual(36, convert("BLT-0001", 3, "box", "each"))

    # Mutant 6: `quantity % box_size != 0` to `quantity % box_size > 1`
    def test_m6_remainder_of_one(self):
        with self.assertRaisesRegex(ValueError, "whole items"):
            convert("BLT-0001", 13, "each", "box")

    # Mutant 7: `quantity // box_size` to `quantity / box_size`
    def test_m7_result_is_an_int(self):
        result = convert("BLT-0001", 24, "each", "box")
        self.assertEqual(2, result)
        self.assertIsInstance(result, int)

    # Mutant 8: `from_unit == to_unit` to `from_unit != to_unit`
    def test_m8_same_unit(self):
        self.assertEqual(5, convert("BLT-0001", 5, "each", "each"))
        self.assertEqual(5, convert("BLT-0001", 5, "box", "box"))
