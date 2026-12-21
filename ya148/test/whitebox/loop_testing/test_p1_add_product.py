"""P1 add_product - white-box: loop testing (Lecture 9).

Tools: unittest, coverage.py.
"""
import unittest

from stock_control.models import Category, Product
from stock_control.products.catalogue import add_product
from stock_control.store import Store


def make_store():
    store = Store()
    store.categories["Plumbing"] = Category("Plumbing")
    store.products["PIP-0001"] = Product("PIP-0001", "Pipe", "Plumbing", 4.5)
    return store


def fill(store, count):
    for number in range(count):
        sku = f"EXT-{number:04d}"
        store.products[sku] = Product(sku, "Extra", "Plumbing", 1.0)


# add_product has no loop of its own, the SKU check is a regular
# expression match and "in store.products" is a dictionary lookup. The
# only thing that grows is the number of products in the store, so the
# store is tested with 0, 1 and many products.
class TestAddProductStoreSize(unittest.TestCase):

    def test_empty_store(self):
        store = Store()
        store.categories["Plumbing"] = Category("Plumbing")
        add_product(store, "TAP-0001", "Tap", "Plumbing", 1.0)
        self.assertEqual(["TAP-0001"], list(store.products))

    def test_one_product(self):
        store = make_store()
        add_product(store, "TAP-0001", "Tap", "Plumbing", 1.0)
        self.assertEqual(2, len(store.products))

    def test_two_products(self):
        store = make_store()
        add_product(store, "TAP-0001", "Tap", "Plumbing", 1.0)
        add_product(store, "VLV-0001", "Valve", "Plumbing", 2.0)
        self.assertEqual(3, len(store.products))

    def test_many_products_new_sku(self):
        store = make_store()
        fill(store, 50)
        add_product(store, "TAP-0001", "Tap", "Plumbing", 1.0)
        self.assertEqual(52, len(store.products))

    def test_many_products_duplicate_sku(self):
        store = make_store()
        fill(store, 50)
        with self.assertRaises(ValueError):
            add_product(store, "EXT-0049", "Tap", "Plumbing", 1.0)
        self.assertEqual(51, len(store.products))

    def test_many_products_first_and_last_sku_are_duplicates(self):
        store = make_store()
        fill(store, 50)
        for sku in ("EXT-0000", "EXT-0049"):
            with self.assertRaises(ValueError):
                add_product(store, sku, "Tap", "Plumbing", 1.0)

    def test_many_adds_in_a_row(self):
        store = Store()
        store.categories["Plumbing"] = Category("Plumbing")
        for number in range(50):
            add_product(store, f"ADD-{number:04d}", "Tap", "Plumbing", 1.0)
        self.assertEqual(50, len(store.products))

    def test_failed_add_does_not_change_store(self):
        store = make_store()
        fill(store, 50)
        with self.assertRaises(ValueError):
            add_product(store, "TAP-0001", "Tap", "Zoo", 1.0)
        self.assertEqual(51, len(store.products))
