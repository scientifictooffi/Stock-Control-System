"""P3 remove_product - white-box: symbolic execution (Lecture 11, research).

Tools: unittest, coverage.py; tree and path conditions in docs/research.
"""
import unittest

from stock_control.models import (Category, Movement, OrderLine, Product,
                                  PurchaseOrder)
from stock_control.products.catalogue import (_is_on_open_order,
                                              remove_product)
from stock_control.store import Store


def make_store():
    store = Store()
    store.categories["Plumbing"] = Category("Plumbing")
    store.products["NEW-0001"] = Product("NEW-0001", "New tap", "Plumbing",
                                         5.0)
    store.products["PIP-0001"] = Product("PIP-0001", "Copper pipe",
                                         "Plumbing", 4.5, 2.0, 10)
    store.products["HIS-0001"] = Product("HIS-0001", "Sold out valve",
                                         "Plumbing", 3.0)
    store.products["ORD-0001"] = Product("ORD-0001", "Ordered tap",
                                         "Plumbing", 6.0)
    store.products["DON-0001"] = Product("DON-0001", "Delivered tap",
                                         "Plumbing", 6.0)
    store.movements.append(Movement("MV-1", "PIP-0001", "receive", 10,
                                    "Main", "2026-11-03"))
    store.movements.append(Movement("MV-2", "HIS-0001", "receive", 2,
                                    "Main", "2026-11-03"))
    store.movements.append(Movement("MV-3", "HIS-0001", "issue", -2,
                                    "Main", "2026-11-04"))
    store.purchase_orders["PO-1"] = PurchaseOrder(
        "PO-1", "SUP-1", [OrderLine("ORD-0001", 5, 6.0)], "sent")
    store.purchase_orders["PO-2"] = PurchaseOrder(
        "PO-2", "SUP-1", [OrderLine("DON-0001", 5, 6.0)], "received")
    return store


class TestRemoveProductSymbolicExecution(unittest.TestCase):

    def test_leaf_1_sku_not_in_products(self):
        with self.assertRaises(ValueError):
            remove_product(make_store(), "NOP-0000")

    def test_leaf_2_open_order_contains_sku(self):
        with self.assertRaises(ValueError):
            remove_product(make_store(), "ORD-0001")

    def test_leaf_3_qty_zero_and_no_history(self):
        store = make_store()
        self.assertEqual("deleted", remove_product(store, "NEW-0001"))

    def test_leaf_4_qty_not_zero(self):
        store = make_store()
        self.assertEqual("archived", remove_product(store, "PIP-0001"))

    def test_leaf_5_qty_zero_and_history(self):
        store = make_store()
        self.assertEqual("archived", remove_product(store, "HIS-0001"))

    def test_leaf_6_order_closed_so_skipped(self):
        store = make_store()
        self.assertEqual("deleted", remove_product(store, "DON-0001"))


class TestIsOnOpenOrderSymbolic(unittest.TestCase):

    def test_leaf_1_no_orders(self):
        # PC: ORDERS is empty
        store = make_store()
        store.purchase_orders.clear()
        self.assertFalse(_is_on_open_order(store, "ORD-0001"))

    def test_leaf_2_order_closed_so_skipped(self):
        # PC: ORDERS[0].status in CLOSED
        self.assertFalse(_is_on_open_order(make_store(), "DON-0001"))

    def test_leaf_3_open_order_has_sku(self):
        # PC: ORDERS[0].status not in CLOSED and any(line.sku == SKU)
        self.assertTrue(_is_on_open_order(make_store(), "ORD-0001"))

    def test_leaf_4_open_order_has_other_sku(self):
        # PC: ORDERS[0].status not in CLOSED and no line.sku == SKU
        self.assertFalse(_is_on_open_order(make_store(), "NEW-0001"))


if __name__ == "__main__":
    unittest.main()
