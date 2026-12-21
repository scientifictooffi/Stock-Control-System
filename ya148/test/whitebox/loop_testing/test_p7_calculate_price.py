"""P7 calculate_price - white-box: loop testing (Lecture 9).

Tools: unittest, coverage.py.
"""
import unittest

from stock_control.models import Product
from stock_control.products.pricing import calculate_price
from stock_control.store import Store


def make_store():
    store = Store()
    store.products["BLT-0001"] = Product("BLT-0001", "Bolt", "Hardware",
                                         10.0, 4.0, 100)
    store.products["NUT-0001"] = Product("NUT-0001", "Nut", "Hardware",
                                         10.0, 9.8, 100)
    store.products["BOX-0001"] = Product("BOX-0001", "Box", "Hardware",
                                         10.0, 8.0, 100)
    return store


TODAY = "2026-06-15"
START = "2026-06-01"
END = "2026-06-30"


def price(sku, quantity, offer=None, today=TODAY, start=START, end=END):
    if offer is None:
        return calculate_price(make_store(), sku, quantity, today)
    return calculate_price(make_store(), sku, quantity, today, offer, start,
                           end)


# calculate_price has no loop of its own, store.products.get is a
# dictionary lookup. The only thing that grows is the number of products
# in the store, so the store is tested with 0, 1 and many products.
class TestCalculatePriceStoreSize(unittest.TestCase):

    def test_empty_store(self):
        with self.assertRaises(ValueError):
            calculate_price(Store(), "BLT-0001", 1, TODAY)

    def test_one_product(self):
        store = Store()
        store.products["ONE-0001"] = Product("ONE-0001", "One", "Misc",
                                             2.0, 1.0, 4)
        self.assertEqual(1.9, calculate_price(store, "ONE-0001", 10, TODAY))

    def test_many_products_price_does_not_change_store(self):
        store = make_store()
        for number in range(50):
            sku = f"EXT-{number:04d}"
            store.products[sku] = Product(sku, "Extra", "Misc", 1.0, 0.5, 9)
        self.assertEqual(0.9, calculate_price(store, "EXT-0049", 50, TODAY))
        self.assertEqual(1.0, store.products["EXT-0049"].price)
        self.assertEqual(53, len(store.products))

    def test_many_products_missing_sku(self):
        store = make_store()
        for number in range(50):
            sku = f"EXT-{number:04d}"
            store.products[sku] = Product(sku, "Extra", "Misc", 1.0, 0.5, 9)
        with self.assertRaises(ValueError):
            calculate_price(store, "EXT-0050", 5, TODAY)


# no fixed upper bound in the code, n = 20 is the chosen store size
N = 20


class TestCalculatePriceStoreSizeN(unittest.TestCase):

    def price_in_store_of(self, size):
        store = Store()
        for number in range(size):
            sku = f"EXT-{number:04d}"
            store.products[sku] = Product(sku, "Extra", "Misc", 1.0, 0.5, 9)
        self.assertEqual(0.9, calculate_price(store, f"EXT-{size - 1:04d}",
                                              50, TODAY))
        self.assertEqual(size, len(store.products))

    def test_m_products(self):
        self.price_in_store_of(10)

    def test_n_minus_one_products(self):
        self.price_in_store_of(N - 1)

    def test_n_products(self):
        self.price_in_store_of(N)

    def test_n_plus_one_products(self):
        self.price_in_store_of(N + 1)

    def test_n_products_missing_sku(self):
        store = Store()
        for number in range(N):
            sku = f"EXT-{number:04d}"
            store.products[sku] = Product(sku, "Extra", "Misc", 1.0, 0.5, 9)
        with self.assertRaises(ValueError):
            calculate_price(store, f"EXT-{N:04d}", 5, TODAY)
