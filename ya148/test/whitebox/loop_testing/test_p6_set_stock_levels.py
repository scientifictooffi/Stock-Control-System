"""P6 set_stock_levels - white-box: loop testing (Lecture 9).

Tools: unittest, coverage.py.
"""
import unittest

from stock_control.models import Product
from stock_control.products.levels import set_stock_levels
from stock_control.store import Store


def make_store():
    store = Store()
    store.products["BLT-0001"] = Product("BLT-0001", "Bolt", "Hardware",
                                         0.5, 0.2, 10)
    store.products["NUT-0001"] = Product("NUT-0001", "Nut", "Hardware",
                                         0.3, 0.1, 3)
    return store


# set_stock_levels has no loop of its own, store.products.get is a
# dictionary lookup. The only thing that grows is the number of products
# in the store, so the store is tested with 0, 1 and many products.
class TestSetStockLevelsStoreSize(unittest.TestCase):

    def test_empty_store(self):
        with self.assertRaises(ValueError):
            set_stock_levels(Store(), "BLT-0001", 1, 10, 5)

    def test_one_product(self):
        store = Store()
        store.products["ONE-0001"] = Product("ONE-0001", "One", "Misc",
                                             1.0, 0.5, 4)
        self.assertIsNone(set_stock_levels(store, "ONE-0001", 2, 10, 5))
        self.assertEqual(10, store.products["ONE-0001"].max_level)

    def test_many_products_only_target_changes(self):
        store = make_store()
        for number in range(50):
            sku = f"EXT-{number:04d}"
            store.products[sku] = Product(sku, "Extra", "Misc", 1.0, 0.5, 9)
        set_stock_levels(store, "EXT-0049", 1, 30, 10)
        changed = [p.sku for p in store.products.values() if p.max_level]
        self.assertEqual(["EXT-0049"], changed)

    def test_many_products_missing_sku(self):
        store = make_store()
        for number in range(50):
            sku = f"EXT-{number:04d}"
            store.products[sku] = Product(sku, "Extra", "Misc", 1.0, 0.5, 9)
        with self.assertRaises(ValueError):
            set_stock_levels(store, "EXT-0050", 1, 30, 10)


# no fixed upper bound in the code, n = 20 is the chosen store size
N = 20


class TestSetStockLevelsStoreSizeN(unittest.TestCase):

    def set_in_store_of(self, size):
        store = Store()
        for number in range(size):
            sku = f"EXT-{number:04d}"
            store.products[sku] = Product(sku, "Extra", "Misc", 1.0, 0.5, 9)
        set_stock_levels(store, f"EXT-{size - 1:04d}", 1, 30, 10)
        changed = [p.sku for p in store.products.values() if p.max_level]
        self.assertEqual([f"EXT-{size - 1:04d}"], changed)
        self.assertEqual(size, len(store.products))

    def test_m_products(self):
        self.set_in_store_of(10)

    def test_n_minus_one_products(self):
        self.set_in_store_of(N - 1)

    def test_n_products(self):
        self.set_in_store_of(N)

    def test_n_plus_one_products(self):
        self.set_in_store_of(N + 1)

    def test_n_products_missing_sku(self):
        store = Store()
        for number in range(N):
            sku = f"EXT-{number:04d}"
            store.products[sku] = Product(sku, "Extra", "Misc", 1.0, 0.5, 9)
        with self.assertRaises(ValueError):
            set_stock_levels(store, f"EXT-{N:04d}", 1, 30, 10)
