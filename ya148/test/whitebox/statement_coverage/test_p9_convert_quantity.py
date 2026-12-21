"""P9 convert_quantity - white-box: statement coverage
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


# every statement of convert_quantity runs at least once, one test for
# every raise and every return
class TestConvertQuantityStatements(unittest.TestCase):

    def test_unknown_product_raise(self):
        with self.assertRaises(ValueError):
            convert("NOPE-0001", 1, "box", "each")

    def test_box_size_raise(self):
        with self.assertRaises(ValueError):
            convert("ODD-0001", 1, "box", "each")

    def test_unknown_unit_raise(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 1, "pallet", "each")

    def test_quantity_raise(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 0, "box", "each")

    def test_same_unit_return(self):
        self.assertEqual(4, convert("BLT-0001", 4, "box", "box"))

    def test_box_to_each_return(self):
        self.assertEqual(48, convert("BLT-0001", 4, "box", "each"))

    def test_not_whole_raise(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 13, "each", "box")

    def test_each_to_box_return(self):
        self.assertEqual(4, convert("BLT-0001", 48, "each", "box"))
