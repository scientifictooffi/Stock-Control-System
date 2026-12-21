"""P9 convert_quantity - white-box: branch coverage
(Lecture 10, coverage.py).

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


# decisions in convert_quantity, each one is taken True and False
#   D1 sku not in the store            D5 from_unit == to_unit
#   D2 box_size < 1                    D6 from_unit == "box"
#   D3 a unit is not in UNITS          D7 quantity % box_size != 0
#   D4 quantity not int or < 1
class TestConvertQuantityBranches(unittest.TestCase):

    def test_d1_true(self):
        with self.assertRaises(ValueError):
            convert("NOPE-0001", 2, "box", "each")

    def test_d1_false_d2_true(self):
        with self.assertRaises(ValueError):
            convert("ODD-0001", 2, "box", "each")

    def test_d2_false_d3_true(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 2, "box", "case")

    def test_d3_false_d4_true(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", -2, "box", "each")

    def test_d4_false_d5_true(self):
        self.assertEqual(2, convert("BLT-0001", 2, "each", "each"))

    def test_d5_false_d6_true(self):
        self.assertEqual(24, convert("BLT-0001", 2, "box", "each"))

    def test_d6_false_d7_true(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 25, "each", "box")

    def test_d7_false(self):
        self.assertEqual(2, convert("BLT-0001", 24, "each", "box"))
