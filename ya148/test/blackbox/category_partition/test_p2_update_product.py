"""P2 update_product - black-box: category partition (Lab 8, TSLGenerator).

Tools: TSLGenerator (frames), unittest, coverage.py.
"""
import unittest

from stock_control.models import Category, Movement, Product
from stock_control.products.catalogue import update_product
from stock_control.store import Store


def make_store():
    store = Store()
    store.categories["Plumbing"] = Category("Plumbing")
    store.categories["Tools"] = Category("Tools")
    store.products["PIP-0001"] = Product("PIP-0001", "Copper pipe",
                                         "Plumbing", 4.5, 2.0, 10)
    store.products["TAP-0001"] = Product("TAP-0001", "Brass tap",
                                         "Plumbing", 12.0)
    store.products["OLD-0001"] = Product("OLD-0001", "Old valve",
                                         "Plumbing", 3.0, status="archived")
    store.movements.append(Movement("MV-1", "PIP-0001", "receipt", 10,
                                    "Main", "2026-11-03"))
    return store


# frames follow p2_update_product.tsl, one test per frame
# PIP-0001 has stock history, TAP-0001 has none
class TestUpdateProductCategoryPartition(unittest.TestCase):

    def test_frame_archived_product(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "OLD-0001", {"name": "New"})

    def test_frame_unknown_sku(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "ZZZ-9999", {"name": "New"})

    def test_frame_field_cannot_be_edited(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "TAP-0001", {"quantity": 5})

    def test_frame_no_changes(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "TAP-0001", {})

    def test_frame_invalid_value(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "TAP-0001", {"price": -1.0})

    def test_frame_sku_with_history(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "PIP-0001", {"sku": "NEW-0001"})

    def test_frame_change_name(self):
        product = update_product(make_store(), "TAP-0001",
                                 {"name": "Chrome tap"})
        self.assertEqual("Chrome tap", product.name)

    def test_frame_change_price(self):
        product = update_product(make_store(), "TAP-0001", {"price": 15.0})
        self.assertEqual(15.0, product.price)

    def test_frame_change_category(self):
        product = update_product(make_store(), "TAP-0001",
                                 {"category": "Tools"})
        self.assertEqual("Tools", product.category)

    def test_frame_change_cost(self):
        product = update_product(make_store(), "TAP-0001", {"cost": 7.0})
        self.assertEqual(7.0, product.cost)

    def test_frame_change_sku(self):
        store = make_store()
        update_product(store, "TAP-0001", {"sku": "NEW-0001"})
        self.assertIn("NEW-0001", store.products)
        self.assertNotIn("TAP-0001", store.products)
