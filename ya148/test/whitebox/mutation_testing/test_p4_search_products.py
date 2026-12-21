"""P4 search_products - white-box: mutation testing (Lecture 10).

One test per hand-checked mutant in README_p4.md, each test fails when
its mutant is applied. Tools: unittest, mutmut commands in the README.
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


class TestSearchProductsMutants(unittest.TestCase):

    # Mutant 1: `quantity <= 0` to `quantity < 0` in `_availability`
    def test_m1_zero_quantity_is_out(self):
        found = search_products(make_store(), availability="out")
        self.assertEqual(["Cordless drill"], names(found))

    # Mutant 2: `quantity < min_level` to `<=` in `_availability`
    def test_m2_quantity_equal_to_minimum(self):
        store = make_store()
        store.products["SAW-0001"] = Product("SAW-0001", "Hand saw",
                                             "Tools", 9.0, 4.0, 5,
                                             min_level=5)
        found = search_products(store, "saw", availability="in_stock")
        self.assertEqual(["Hand saw"], names(found))

    # Mutant 3: `min_price < 0` to `min_price <= 0`
    def test_m3_min_price_zero(self):
        found = search_products(make_store(), "tap", min_price=0)
        self.assertEqual(["Brass tap"], names(found))

    # Mutant 4: `min_price > max_price` to `>=`
    def test_m4_equal_price_limits(self):
        found = search_products(make_store(), min_price=8.5, max_price=8.5)
        self.assertEqual(["Copper pipe"], names(found))

    # Mutant 5: `min_price is not None and max_price` to `or`
    def test_m5_only_min_price(self):
        found = search_products(make_store(), "tap", min_price=5)
        self.assertEqual(["Brass tap"], names(found))

    # Mutant 6: `name.strip().lower()` without `.lower()` (needle)
    def test_m6_search_ignores_case(self):
        found = search_products(make_store(), "  COPPER ")
        self.assertEqual(["Copper pipe"], names(found))

    # Mutant 7: `status == "archived"` to `"active"`
    def test_m7_archived_only_match(self):
        with self.assertRaises(LookupError):
            search_products(make_store(), "old")

    # Mutant 8: `continue` to `pass` for archived products
    def test_m8_archived_is_skipped(self):
        found = search_products(make_store(), "pipe")
        self.assertEqual(["Copper pipe", "Pipe cutter"], names(found))

    # Mutant 9: `product.price < min_price` to `<=`
    def test_m9_price_equal_to_min(self):
        found = search_products(make_store(), "pipe", min_price=8.5)
        self.assertIn("Copper pipe", names(found))

    # Mutant 10: `product.price > max_price` to `>=`
    def test_m10_price_equal_to_max(self):
        found = search_products(make_store(), "pipe", max_price=8.5)
        self.assertEqual(["Copper pipe"], names(found))

    # Mutant 11: `_availability(product) != availability` to `==`
    def test_m11_availability_filter(self):
        found = search_products(make_store(), availability="low")
        self.assertEqual(["Brass tap"], names(found))

    # Mutant 12: `if not found` to `if found`
    def test_m12_nothing_found(self):
        with self.assertRaisesRegex(LookupError, "no products match"):
            search_products(make_store(), "zzz")
