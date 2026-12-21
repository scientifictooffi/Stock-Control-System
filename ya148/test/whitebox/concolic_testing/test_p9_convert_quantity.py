"""P9 convert_quantity - white-box: concolic testing (Lecture 11, research).

Tools: unittest, coverage.py; iterations in docs/research.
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


# Concolic run of convert_quantity, see docs/research/P9_convert_quantity.md.
# Start with one random input, then negate the last decision of the path
# condition each round to get the next input. Concrete values for BLT-0001
# (box_size 12) are used.
class TestConvertQuantityConcolic(unittest.TestCase):

    # iteration 0 (seed): BLT-0001, 5, each -> each, the same unit path
    def test_iteration_0_seed(self):
        self.assertEqual(5, convert("BLT-0001", 5, "each", "each"))

    # iteration 1: negate D5 (from == to), now each -> box with 5 % 12 != 0
    def test_iteration_1_not_same_unit(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 5, "each", "box")

    # iteration 2: negate D7 (remainder), so 12 % 12 == 0
    def test_iteration_2_no_remainder(self):
        self.assertEqual(1, convert("BLT-0001", 12, "each", "box"))

    # iteration 3: negate D6 (from == each) from iteration 1, box -> each
    def test_iteration_3_from_box(self):
        self.assertEqual(60, convert("BLT-0001", 5, "box", "each"))

    # iteration 4: negate D4 (Q is a whole number >= 1), Q = 0
    def test_iteration_4_quantity_below_one(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 0, "each", "each")

    # iteration 5: negate the isinstance part of D4, Q = 5.5
    def test_iteration_5_quantity_not_int(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 5.5, "each", "each")

    # iteration 6: negate D3 (to unit known), TO = "lot"
    def test_iteration_6_to_unit_unknown(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 5, "each", "lot")

    # iteration 7: negate the from part of D3, FROM = "lot"
    def test_iteration_7_from_unit_unknown(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 5, "lot", "each")

    # iteration 8: negate D2 (box_size >= 1), solver gives B = 0
    def test_iteration_8_box_size_zero(self):
        with self.assertRaises(ValueError):
            convert("ODD-0001", 5, "each", "each")

    # iteration 9: negate D1 (sku in store), solver gives a new sku
    def test_iteration_9_unknown_sku(self):
        with self.assertRaises(ValueError):
            convert("NEW-0001", 5, "each", "each")
