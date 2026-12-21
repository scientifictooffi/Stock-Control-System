"""P3 remove_product - black-box: category partition (Lab 8, TSLGenerator).

Tools: TSLGenerator (frames), unittest, coverage.py.
"""
import unittest

from stock_control.models import (Category, Movement, OrderLine, Product,
                                  PurchaseOrder)
from stock_control.products.catalogue import remove_product
from stock_control.store import Store


def make_store(quantity=0, history=False, order=None):
    store = Store()
    store.categories["Plumbing"] = Category("Plumbing")
    store.products["PIP-0001"] = Product("PIP-0001", "Copper pipe",
                                         "Plumbing", 4.5, 2.0, quantity)
    if history:
        store.movements.append(Movement("MV-1", "PIP-0001", "receipt", 10,
                                        "Main", "2026-11-03"))
    if order is not None:
        store.purchase_orders["PO-1"] = PurchaseOrder(
            "PO-1", "SUP-1", [OrderLine("PIP-0001", 5, 2.0)], order)
    return store


# frames follow p3_remove_product.tsl, one test per frame
# "closed order" is a received purchase order, "open order" is a sent one
class TestRemoveProductCategoryPartition(unittest.TestCase):

    def test_frame_unknown_sku(self):
        with self.assertRaises(ValueError):
            remove_product(make_store(), "ZZZ-9999")

    def test_frame_open_order(self):
        store = make_store(order="sent")
        with self.assertRaises(ValueError):
            remove_product(store, "PIP-0001")
        self.assertIn("PIP-0001", store.products)

    def test_frame_zero_stock_no_history_no_order(self):
        store = make_store()
        self.assertEqual("deleted", remove_product(store, "PIP-0001"))
        self.assertNotIn("PIP-0001", store.products)

    def test_frame_zero_stock_no_history_closed_order(self):
        store = make_store(order="received")
        self.assertEqual("deleted", remove_product(store, "PIP-0001"))
        self.assertNotIn("PIP-0001", store.products)

    def test_frame_zero_stock_history_no_order(self):
        store = make_store(history=True)
        self.assertEqual("archived", remove_product(store, "PIP-0001"))
        self.assertEqual("archived", store.products["PIP-0001"].status)

    def test_frame_zero_stock_history_closed_order(self):
        store = make_store(history=True, order="received")
        self.assertEqual("archived", remove_product(store, "PIP-0001"))
        self.assertEqual("archived", store.products["PIP-0001"].status)

    def test_frame_stock_no_history_no_order(self):
        store = make_store(quantity=5)
        self.assertEqual("archived", remove_product(store, "PIP-0001"))
        self.assertEqual("archived", store.products["PIP-0001"].status)

    def test_frame_stock_no_history_closed_order(self):
        store = make_store(quantity=5, order="received")
        self.assertEqual("archived", remove_product(store, "PIP-0001"))
        self.assertEqual("archived", store.products["PIP-0001"].status)

    def test_frame_stock_history_no_order(self):
        store = make_store(quantity=5, history=True)
        self.assertEqual("archived", remove_product(store, "PIP-0001"))
        self.assertEqual("archived", store.products["PIP-0001"].status)

    def test_frame_stock_history_closed_order(self):
        store = make_store(quantity=5, history=True, order="received")
        self.assertEqual("archived", remove_product(store, "PIP-0001"))
        self.assertEqual("archived", store.products["PIP-0001"].status)
