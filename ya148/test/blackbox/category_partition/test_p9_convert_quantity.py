"""P9 convert_quantity - black-box: category partition
(Lab 8, TSLGenerator).

Tools: TSLGenerator (frames), unittest, coverage.py.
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


def run(size, quantity, from_unit, to_unit, sku="BLT-0001"):
    # builds the store for one frame of p9_convert_quantity.tsl
    store = make_store()
    store.products["BLT-0001"].box_size = size
    return convert_quantity(store, sku, quantity, from_unit, to_unit)


# frames follow p9_convert_quantity.tsl, one test per frame
# BLT-0001 gets the box size of the frame, 12 is used for "2 or more"
class TestConvertQuantityCategoryPartition(unittest.TestCase):

    def test_frame_product_not_in_store(self):
        with self.assertRaises(ValueError):
            run(12, 24, "box", "each", "NOPE-0001")

    def test_frame_box_size_not_set(self):
        with self.assertRaises(ValueError):
            run(0, 24, "box", "each")

    def test_frame_from_unit_not_a_unit(self):
        with self.assertRaises(ValueError):
            run(12, 24, "crate", "each")

    def test_frame_to_unit_not_a_unit(self):
        with self.assertRaises(ValueError):
            run(12, 24, "each", "crate")

    def test_frame_quantity_zero_or_less(self):
        with self.assertRaises(ValueError):
            run(12, 0, "box", "each")

    def test_frame_quantity_not_whole(self):
        with self.assertRaises(ValueError):
            run(12, 2.5, "box", "each")

    def test_frame_size_one_each_each(self):
        self.assertEqual(5, run(1, 5, "each", "each"))

    def test_frame_size_one_each_box(self):
        self.assertEqual(5, run(1, 5, "each", "box"))

    def test_frame_size_one_box_each(self):
        self.assertEqual(5, run(1, 5, "box", "each"))

    def test_frame_size_one_box_box(self):
        self.assertEqual(5, run(1, 5, "box", "box"))

    def test_frame_bigger_multiple_each_each(self):
        self.assertEqual(24, run(12, 24, "each", "each"))

    def test_frame_bigger_multiple_each_box(self):
        self.assertEqual(2, run(12, 24, "each", "box"))

    def test_frame_bigger_multiple_box_each(self):
        self.assertEqual(288, run(12, 24, "box", "each"))

    def test_frame_bigger_multiple_box_box(self):
        self.assertEqual(24, run(12, 24, "box", "box"))

    def test_frame_bigger_not_multiple_each_each(self):
        self.assertEqual(30, run(12, 30, "each", "each"))

    def test_frame_bigger_not_multiple_each_box(self):
        with self.assertRaises(ValueError):
            run(12, 30, "each", "box")

    def test_frame_bigger_not_multiple_box_each(self):
        self.assertEqual(360, run(12, 30, "box", "each"))

    def test_frame_bigger_not_multiple_box_box(self):
        self.assertEqual(30, run(12, 30, "box", "box"))
