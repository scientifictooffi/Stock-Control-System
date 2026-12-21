"""P1 add_product - black-box: category partition (Lab 8, TSLGenerator).

Tools: TSLGenerator (frames), unittest, coverage.py.
"""
import unittest

from stock_control.models import Category, Product
from stock_control.products.catalogue import add_product
from stock_control.store import Store


def make_store():
    store = Store()
    store.categories["Plumbing"] = Category("Plumbing")
    store.products["PIP-0001"] = Product("PIP-0001", "Copper pipe",
                                         "Plumbing", 4.5, 2.0, 10)
    return store


# frames follow p1_add_product.tsl, one test per frame
class TestAddProductCategoryPartition(unittest.TestCase):

    def test_frame_wrong_sku_format(self):
        with self.assertRaises(ValueError):
            add_product(make_store(), "pipe1", "Tap", "Plumbing", 5.0)

    def test_frame_sku_already_used(self):
        with self.assertRaises(ValueError):
            add_product(make_store(), "PIP-0001", "Tap", "Plumbing", 5.0)

    def test_frame_blank_name(self):
        with self.assertRaises(ValueError):
            add_product(make_store(), "TAP-0001", "   ", "Plumbing", 5.0)

    def test_frame_price_zero(self):
        with self.assertRaises(ValueError):
            add_product(make_store(), "TAP-0001", "Tap", "Plumbing", 0)

    def test_frame_price_negative(self):
        with self.assertRaises(ValueError):
            add_product(make_store(), "TAP-0001", "Tap", "Plumbing", -1.0)

    def test_frame_quantity_negative(self):
        with self.assertRaises(ValueError):
            add_product(make_store(), "TAP-0001", "Tap", "Plumbing", 5.0,
                        -1)

    def test_frame_unknown_category(self):
        with self.assertRaises(ValueError):
            add_product(make_store(), "TAP-0001", "Tap", "Garden", 5.0)

    def test_frame_zero_quantity_no_cost(self):
        store = make_store()
        product = add_product(store, "TAP-0001", "Tap", "Plumbing", 5.0)
        self.assertEqual(0, product.quantity)
        self.assertEqual(0.0, product.cost)
        self.assertIs(product, store.products["TAP-0001"])

    def test_frame_zero_quantity_with_cost(self):
        product = add_product(make_store(), "TAP-0001", "Tap", "Plumbing",
                              5.0, 0, 2.5)
        self.assertEqual(0, product.quantity)
        self.assertEqual(2.5, product.cost)

    def test_frame_positive_quantity_no_cost(self):
        product = add_product(make_store(), "TAP-0001", "Tap", "Plumbing",
                              5.0, 7)
        self.assertEqual(7, product.quantity)
        self.assertEqual(0.0, product.cost)

    def test_frame_positive_quantity_with_cost(self):
        product = add_product(make_store(), "TAP-0001", "Tap", "Plumbing",
                              5.0, 7, 2.5)
        self.assertEqual(7, product.quantity)
        self.assertEqual(2.5, product.cost)
