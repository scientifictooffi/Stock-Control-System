"""P9 convert_quantity - white-box: loop testing (Lecture 9).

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


# convert_quantity has no loop. The only thing that repeats is the lookup
# in store.products (a dictionary), which is not a loop in the code. So
# loop testing here only varies the size of the store: 0, 1 and many
# products, and many calls on the same store.
class TestConvertQuantityStoreSize(unittest.TestCase):

    def test_empty_store(self):
        with self.assertRaises(ValueError):
            convert_quantity(Store(), "BLT-0001", 1, "box", "each")

    def test_store_with_one_product(self):
        store = Store()
        store.products["BLT-0001"] = Product("BLT-0001", "Bolt", "Hardware",
                                             2.5, 1.0, 100, box_size=6)
        self.assertEqual(18, convert_quantity(store, "BLT-0001", 3,
                                              "box", "each"))

    def test_store_with_one_product_other_sku(self):
        store = Store()
        store.products["BLT-0001"] = Product("BLT-0001", "Bolt", "Hardware",
                                             2.5, 1.0, 100, box_size=6)
        with self.assertRaises(ValueError):
            convert_quantity(store, "NUT-0001", 3, "box", "each")

    def test_store_with_many_products(self):
        store = Store()
        for number in range(1, 501):
            sku = f"ITM-{number:04d}"
            store.products[sku] = Product(sku, "Item", "Hardware", 1.0,
                                          0.5, 10, box_size=number)
        self.assertEqual(500 * 7, convert_quantity(store, "ITM-0500", 7,
                                                   "box", "each"))
        self.assertEqual(7, convert_quantity(store, "ITM-0007", 49,
                                             "each", "box"))
        self.assertEqual(3, convert_quantity(store, "ITM-0001", 3,
                                             "each", "box"))

    def test_many_calls_on_one_store(self):
        store = make_store()
        for boxes in range(1, 101):
            items = convert_quantity(store, "BLT-0001", boxes, "box", "each")
            self.assertEqual(boxes * 12, items)
            self.assertEqual(boxes, convert_quantity(
                store, "BLT-0001", items, "each", "box"))


# no fixed upper bound in the code, n = 20 is the chosen store size
N = 20


class TestConvertQuantityStoreSizeN(unittest.TestCase):

    def convert_in_store_of(self, size):
        store = Store()
        for number in range(1, size + 1):
            sku = f"ITM-{number:04d}"
            store.products[sku] = Product(sku, "Item", "Hardware", 1.0,
                                          0.5, 10, box_size=number)
        last = f"ITM-{size:04d}"
        self.assertEqual(size * 7, convert_quantity(store, last, 7,
                                                    "box", "each"))
        self.assertEqual(7, convert_quantity(store, last, size * 7,
                                             "each", "box"))
        self.assertEqual(size, len(store.products))

    def test_m_products(self):
        self.convert_in_store_of(10)

    def test_n_minus_one_products(self):
        self.convert_in_store_of(N - 1)

    def test_n_products(self):
        self.convert_in_store_of(N)

    def test_n_plus_one_products(self):
        self.convert_in_store_of(N + 1)

    def test_n_products_missing_sku(self):
        store = Store()
        for number in range(1, N + 1):
            sku = f"ITM-{number:04d}"
            store.products[sku] = Product(sku, "Item", "Hardware", 1.0,
                                          0.5, 10, box_size=number)
        with self.assertRaises(ValueError):
            convert_quantity(store, f"ITM-{N + 1:04d}", 1, "box", "each")
