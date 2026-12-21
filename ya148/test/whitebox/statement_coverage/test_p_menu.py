"""P1-P9 menu wrappers in main.py - white-box: statement coverage
(Lecture 10, coverage.py).

Tools: unittest, unittest.mock, coverage.py.
"""
# input() is replaced with patch, see
# https://docs.python.org/3/library/unittest.mock.html#patch
# importing main only defines functions, the menu starts under
# if __name__ == "__main__", so the import is safe
import os
import tempfile
import unittest
from unittest.mock import patch

import main
from stock_control.models import Category, Product
from stock_control.store import Store


def make_store():
    store = Store()
    store.categories["Plumbing"] = Category("Plumbing")
    store.products["PIP-0001"] = Product("PIP-0001", "Copper pipe",
                                         "Plumbing", 4.5, 2.0, 20,
                                         box_size=10)
    return store


def answers(*values):
    return patch("builtins.input", side_effect=list(values))


# every statement of the nine wrappers runs in one of these tests
class TestMenuWrappersStatements(unittest.TestCase):

    def test_p1_add_product(self):
        store = make_store()
        with answers("TAP-0001", "Brass tap", "Plumbing", "12.5", "5",
                     "6.0"):
            product = main.p1_add_product(store)
        self.assertIs(product, store.products["TAP-0001"])
        self.assertEqual(12.5, product.price)
        self.assertEqual(5, product.quantity)

    def test_p2_update_product(self):
        store = make_store()
        with answers("PIP-0001", "price", "9.99"):
            main.p2_update_product(store)
        self.assertEqual(9.99, store.products["PIP-0001"].price)

    def test_p3_remove_product(self):
        store = make_store()
        store.products["PIP-0001"].quantity = 0
        with answers("PIP-0001"):
            result = main.p3_remove_product(store)
        self.assertEqual("deleted", result)
        self.assertNotIn("PIP-0001", store.products)

    def test_p4_search_products(self):
        with answers("copper", "Plumbing", "1", "10", "in_stock"):
            result = main.p4_search_products(make_store())
        self.assertEqual(["PIP-0001 Copper pipe 4.5 qty=20"], result)

    def test_p5_manage_category(self):
        store = make_store()
        with answers("add", "Taps", "Plumbing"):
            category = main.p5_manage_category(store)
        self.assertEqual("Plumbing", category.parent)
        self.assertIn("Taps", store.categories)

    def test_p6_set_stock_levels(self):
        store = make_store()
        with answers("PIP-0001", "5", "50", "10"):
            main.p6_set_stock_levels(store)
        product = store.products["PIP-0001"]
        self.assertEqual((5, 50, 10), (product.min_level,
                                       product.max_level,
                                       product.reorder_level))

    def test_p7_calculate_price(self):
        with answers("PIP-0001", "10", ""):
            price = main.p7_calculate_price(make_store())
        self.assertEqual(4.27, price)

    def test_p8_import_products(self):
        store = make_store()
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "products.csv")
            with open(path, "w", newline="") as csv_file:
                csv_file.write("sku,name,category,price,quantity\n"
                               "NEW-0001,Bolt,Plumbing,2.5,10\n")
            with answers(path):
                result = main.p8_import_products(store)
        self.assertEqual({"added": 1, "skipped": 0, "rejected": 0},
                         result)
        self.assertIn("NEW-0001", store.products)

    def test_p9_convert_quantity(self):
        with answers("PIP-0001", "2", "box", "each"):
            result = main.p9_convert_quantity(make_store())
        self.assertEqual(20, result)
