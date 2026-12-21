"""P4 search_products - white-box: loop testing (Lecture 9).

Tools: unittest, coverage.py.
"""
import unittest

from stock_control.models import Category, Product
from stock_control.products.search import search_products
from stock_control.store import Store


def make_store():
    store = Store()
    store.categories["Plumbing"] = Category("Plumbing")
    store.categories["Tools"] = Category("Tools")
    store.products["PIP-0001"] = Product("PIP-0001", "Copper pipe",
                                         "Plumbing", 8.5, 4.0, 40,
                                         min_level=5)
    store.products["TAP-0001"] = Product("TAP-0001", "Brass tap",
                                         "Plumbing", 12.0, 6.0, 3,
                                         min_level=5)
    store.products["DRL-0001"] = Product("DRL-0001", "Cordless drill",
                                         "Tools", 89.0, 55.0, 0,
                                         min_level=1)
    store.products["CUT-0001"] = Product("CUT-0001", "Pipe cutter",
                                         "Tools", 15.0, 7.0, 10,
                                         min_level=5)
    store.products["OLD-0001"] = Product("OLD-0001", "Old pipe valve",
                                         "Plumbing", 3.0, 1.0, 9,
                                         status="archived")
    return store


def names(products):
    return [product.name for product in products]


def small_store(count, status="active"):
    store = Store()
    store.categories["Plumbing"] = Category("Plumbing")
    for number in range(count):
        sku = f"EXT-{number:04d}"
        store.products[sku] = Product(sku, f"Item {number:02d}", "Plumbing",
                                      1.0 + number, 0.5, 5, min_level=2,
                                      status=status)
    return store


# Loop: "for product in store.products.values()" in search_products. The
# four "continue" lines (archived, name, category, price, availability) can
# leave an iteration early, products that pass them are appended to found.
class TestSearchProductsLoop(unittest.TestCase):

    # Case 1: zero iterations, nothing in the store
    def test_zero_products(self):
        with self.assertRaises(LookupError):
            search_products(small_store(0))

    # Case 2: one iteration, product kept
    def test_one_product_kept(self):
        self.assertEqual(["Item 00"],
                         names(search_products(small_store(1))))

    # Case 2: one iteration, product skipped by continue
    def test_one_product_skipped(self):
        with self.assertRaises(LookupError):
            search_products(small_store(1), "zzz")

    # Case 3: two iterations, both kept, then sorted by name
    def test_two_products_sorted(self):
        store = small_store(2)
        store.products["EXT-0000"].name = "Zinc"
        self.assertEqual(["Item 01", "Zinc"], names(search_products(store)))

    # Case 3: two iterations, one kept and one skipped
    def test_two_products_one_skipped(self):
        self.assertEqual(["Item 01"],
                         names(search_products(small_store(2), "1")))

    # Case 4: typical number of products
    def test_typical_store(self):
        self.assertEqual(["Brass tap", "Copper pipe", "Cordless drill",
                          "Pipe cutter"],
                         names(search_products(make_store())))

    def test_typical_store_with_filters(self):
        self.assertEqual(["Pipe cutter"],
                         names(search_products(make_store(), "pipe",
                                               "Tools", 10, 20, "in_stock")))

    # Case 5: many iterations
    def test_many_products_all_kept(self):
        found = search_products(small_store(50))
        self.assertEqual(50, len(found))
        self.assertEqual("Item 00", found[0].name)
        self.assertEqual("Item 49", found[-1].name)

    def test_many_products_some_skipped(self):
        found = search_products(small_store(50), min_price=41, max_price=45)
        self.assertEqual(["Item 40", "Item 41", "Item 42", "Item 43",
                          "Item 44"], names(found))

    def test_many_products_none_match(self):
        with self.assertRaises(LookupError):
            search_products(small_store(50), "zzz")

    def test_many_products_all_archived(self):
        with self.assertRaises(LookupError):
            search_products(small_store(50, "archived"))

    # Early exit (continue) in the first iteration, middle and last one
    def test_first_product_archived(self):
        store = small_store(5)
        store.products["EXT-0000"].status = "archived"
        self.assertEqual(4, len(search_products(store)))

    def test_middle_product_archived(self):
        store = small_store(5)
        store.products["EXT-0002"].status = "archived"
        self.assertNotIn("Item 02", names(search_products(store)))

    def test_last_product_archived(self):
        store = small_store(5)
        store.products["EXT-0004"].status = "archived"
        self.assertEqual(4, len(search_products(store)))

    # Early exit by availability continue, 50 products with stock 0
    def test_many_products_availability_continue(self):
        store = small_store(50)
        for product in store.products.values():
            product.quantity = 0
        with self.assertRaises(LookupError):
            search_products(store, availability="in_stock")


# no fixed upper bound in the code, n = 20 is the chosen loop size
N = 20


class TestSearchProductsLoopSizeN(unittest.TestCase):

    def search_all(self, count):
        found = search_products(small_store(count))
        self.assertEqual(count, len(found))
        self.assertEqual("Item 00", found[0].name)
        self.assertEqual(f"Item {count - 1:02d}", found[-1].name)

    def test_m_products(self):
        self.search_all(10)

    def test_n_minus_one_products(self):
        self.search_all(N - 1)

    def test_n_products(self):
        self.search_all(N)

    def test_n_plus_one_products(self):
        self.search_all(N + 1)

    def test_n_products_only_last_matches(self):
        found = search_products(small_store(N), f"Item {N - 1}")
        self.assertEqual([f"Item {N - 1}"], names(found))

    def test_n_plus_one_products_none_match(self):
        with self.assertRaises(LookupError):
            search_products(small_store(N + 1), "zzz")
