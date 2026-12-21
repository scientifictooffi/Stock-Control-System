"""P9 convert_quantity - black-box: equivalence partitioning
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


# one test per equivalence class. BLT-0001 has box_size 12, NUT-0001 has 1
# and ODD-0001 has 0 (box size not set).
class TestConvertQuantityClasses(unittest.TestCase):

    def test_boxes_to_items(self):
        self.assertEqual(36, convert("BLT-0001", 3, "box", "each"))

    def test_items_to_boxes_exact(self):
        self.assertEqual(3, convert("BLT-0001", 36, "each", "box"))

    def test_items_not_filling_a_box_rejected(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 30, "each", "box")

    def test_same_unit_each(self):
        self.assertEqual(7, convert("BLT-0001", 7, "each", "each"))

    def test_same_unit_box(self):
        self.assertEqual(7, convert("BLT-0001", 7, "box", "box"))

    def test_box_of_one(self):
        self.assertEqual(5, convert("NUT-0001", 5, "box", "each"))

    def test_unknown_sku_rejected(self):
        with self.assertRaises(ValueError):
            convert("NOPE-0001", 1, "box", "each")

    def test_box_size_not_set_rejected(self):
        with self.assertRaises(ValueError):
            convert("ODD-0001", 2, "box", "each")

    def test_unknown_from_unit_rejected(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 2, "pallet", "each")

    def test_unknown_to_unit_rejected(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 2, "box", "pallet")

    def test_unit_names_are_case_sensitive(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 2, "Box", "each")

    def test_zero_quantity_rejected(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 0, "box", "each")

    def test_negative_quantity_rejected(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", -12, "each", "box")

    def test_fraction_quantity_rejected(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", 1.5, "box", "each")

    def test_text_quantity_rejected(self):
        with self.assertRaises(ValueError):
            convert("BLT-0001", "3", "box", "each")

    def test_result_is_an_int(self):
        self.assertIs(int, type(convert("BLT-0001", 2, "box", "each")))

    def test_store_is_not_changed(self):
        store = make_store()
        convert_quantity(store, "BLT-0001", 3, "box", "each")
        self.assertEqual(100, store.products["BLT-0001"].quantity)
        self.assertEqual(12, store.products["BLT-0001"].box_size)
