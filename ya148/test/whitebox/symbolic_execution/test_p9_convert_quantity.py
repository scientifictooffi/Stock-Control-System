"""P9 convert_quantity - white-box: symbolic execution
(Lecture 11, research).

Tools: unittest, coverage.py; tree and path conditions in docs/research.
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


# Path conditions of convert_quantity, one input per leaf (see
# docs/research/P9_convert_quantity.md). Symbols: SKU, Q, FROM, TO and
# B = box size of the product (BLT-0001 has B = 12). No loop, so no
# unrolling is needed.
class TestConvertQuantitySymbolic(unittest.TestCase):

    def test_leaf_sku_unknown(self):
        # SKU not in store
        with self.assertRaises(ValueError):
            convert("NOPE-0001", 1, "box", "each")

    def test_leaf_box_size_below_one(self):
        # SKU in store & B < 1
        with self.assertRaises(ValueError):
            convert("ODD-0001", 1, "box", "each")

    def test_leaf_from_unit_unknown(self):
        # B >= 1 & FROM not in UNITS
        with self.assertRaises(ValueError):
            convert("BLT-0001", 1, "x", "each")

    def test_leaf_to_unit_unknown(self):
        # B >= 1 & FROM in UNITS & TO not in UNITS
        with self.assertRaises(ValueError):
            convert("BLT-0001", 1, "each", "x")

    def test_leaf_quantity_not_int(self):
        # units fine & Q is not an int
        with self.assertRaises(ValueError):
            convert("BLT-0001", "1", "each", "box")

    def test_leaf_quantity_below_one(self):
        # units fine & Q is an int & Q < 1
        with self.assertRaises(ValueError):
            convert("BLT-0001", 0, "each", "box")

    def test_leaf_same_unit(self):
        # Q >= 1 & FROM == TO
        self.assertEqual(1, convert("BLT-0001", 1, "each", "each"))

    def test_leaf_box_to_each(self):
        # Q >= 1 & FROM != TO & FROM == box
        self.assertEqual(12, convert("BLT-0001", 1, "box", "each"))

    def test_leaf_each_to_box_remainder(self):
        # FROM == each, TO == box & Q % B != 0 (Q = 1, B = 12)
        with self.assertRaises(ValueError):
            convert("BLT-0001", 1, "each", "box")

    def test_leaf_each_to_box_exact(self):
        # FROM == each, TO == box & Q % B == 0 (Q = 12, B = 12)
        self.assertEqual(1, convert("BLT-0001", 12, "each", "box"))
