"""P3 remove_product - white-box: condition testing (Lecture 9).

Tools: unittest, coverage.py.
"""
import unittest

from stock_control.models import (Category, Movement, OrderLine, Product,
                                  PurchaseOrder)
from stock_control.products.catalogue import remove_product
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


class TestRemoveProductConditions(unittest.TestCase):

    # sku not in store.products: ("NOP-0000") -> T, ("NEW-0001") -> F
    def test_product_missing(self):
        with self.assertRaises(ValueError):
            remove_product(make_store(), "NOP-0000")

    def test_product_exists(self):
        self.assertEqual("deleted", remove_product(make_store(), "NEW-0001"))

    # order.status in CLOSED_ORDER_STATUSES: each closed status -> T
    # ("sent") -> F
    def test_order_status_received_is_closed(self):
        self.assertEqual("deleted", remove_product(make_store(), "DON-0001"))

    def test_order_status_cancelled_is_closed(self):
        store = make_store()
        store.purchase_orders["PO-1"].status = "cancelled"
        self.assertEqual("deleted", remove_product(store, "ORD-0001"))

    def test_order_status_closed_is_closed(self):
        store = make_store()
        store.purchase_orders["PO-1"].status = "closed"
        self.assertEqual("deleted", remove_product(store, "ORD-0001"))

    def test_order_status_sent_is_open(self):
        with self.assertRaises(ValueError):
            remove_product(make_store(), "ORD-0001")

    # any(line.sku == sku for line in order.lines) on an open order
    # (line is for the sku) -> T, (line is for another sku) -> F
    def test_open_order_line_matches(self):
        with self.assertRaises(ValueError):
            remove_product(make_store(), "ORD-0001")

    def test_open_order_line_for_other_sku(self):
        self.assertEqual("deleted", remove_product(make_store(), "NEW-0001"))

    # _is_on_open_order(store, sku): (T) -> rejected, (F) -> goes on
    def test_on_open_order_true(self):
        with self.assertRaises(ValueError):
            remove_product(make_store(), "ORD-0001")

    def test_on_open_order_false(self):
        self.assertEqual("archived", remove_product(make_store(), "PIP-0001"))

    # product.quantity == 0 and not _has_stock_history(store, sku)
    # (A = quantity is 0, B = no stock history)
    # (T, T) -> deleted, NEW-0001
    # (T, F) -> archived, HIS-0001 has movements
    # (F, -) -> archived, history is not looked at, PIP-0001
    # (F, T) -> archived, stock but no movements
    def test_zero_stock_no_history_tt(self):
        store = make_store()
        self.assertEqual("deleted", remove_product(store, "NEW-0001"))
        self.assertNotIn("NEW-0001", store.products)

    def test_zero_stock_with_history_tf(self):
        store = make_store()
        self.assertEqual("archived", remove_product(store, "HIS-0001"))
        self.assertEqual("archived", store.products["HIS-0001"].status)

    def test_stock_with_history_fx(self):
        self.assertEqual("archived", remove_product(make_store(), "PIP-0001"))

    def test_stock_without_history_ft(self):
        store = make_store()
        store.products["NEW-0001"].quantity = 3
        self.assertEqual("archived", remove_product(store, "NEW-0001"))
        self.assertIn("NEW-0001", store.products)

    # movement.sku == sku (inside _has_stock_history)
    # (movement for the sku) -> T, (movement for another sku) -> F
    def test_movement_for_the_sku(self):
        self.assertEqual("archived", remove_product(make_store(), "HIS-0001"))

    def test_movement_for_other_sku(self):
        self.assertEqual("deleted", remove_product(make_store(), "NEW-0001"))
