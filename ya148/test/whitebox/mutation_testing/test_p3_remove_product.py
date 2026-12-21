"""P3 remove_product - white-box: mutation testing (Lecture 10).

One test per hand-checked mutant in README_p3.md, each test fails when
its mutant is applied. Tools: unittest, mutmut commands in the README.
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


class TestRemoveProductMutants(unittest.TestCase):

    # Mutant 1: `movement.sku == sku` to `!=` in `_has_stock_history`
    def test_m1_history_of_this_sku(self):
        store = make_store()
        self.assertEqual("archived", remove_product(store, "HIS-0001"))
        self.assertEqual("deleted", remove_product(store, "NEW-0001"))

    # Mutant 2: `order.status in CLOSED_ORDER_STATUSES` to `not in`
    def test_m2_open_order_blocks_removal(self):
        with self.assertRaisesRegex(ValueError, "open purchase order"):
            remove_product(make_store(), "ORD-0001")

    # Mutant 3: remove `"received"` from `CLOSED_ORDER_STATUSES`
    def test_m3_received_order_is_closed(self):
        self.assertEqual("deleted", remove_product(make_store(), "DON-0001"))

    # Mutant 4: remove `"closed"` from `CLOSED_ORDER_STATUSES`
    def test_m4_closed_order_is_closed(self):
        store = make_store()
        store.purchase_orders["PO-3"] = PurchaseOrder(
            "PO-3", "SUP-1", [OrderLine("NEW-0001", 5, 5.0)], "closed")
        self.assertEqual("deleted", remove_product(store, "NEW-0001"))

    # Mutant 5: `continue` to `pass` for closed orders
    def test_m5_closed_order_is_skipped(self):
        store = make_store()
        store.purchase_orders["PO-3"] = PurchaseOrder(
            "PO-3", "SUP-1", [OrderLine("NEW-0001", 5, 5.0)], "cancelled")
        self.assertEqual("deleted", remove_product(store, "NEW-0001"))

    # Mutant 6: `line.sku == sku` to `!=` in `_is_on_open_order`
    def test_m6_other_product_on_open_order(self):
        self.assertEqual("deleted", remove_product(make_store(), "NEW-0001"))

    # Mutant 7: `return True` to `return False` in `_is_on_open_order`
    def test_m7_open_order_found(self):
        store = make_store()
        with self.assertRaises(ValueError):
            remove_product(store, "ORD-0001")
        self.assertIn("ORD-0001", store.products)

    # Mutant 8: `quantity == 0 and` to `quantity == 0 or`
    def test_m8_stock_without_history(self):
        store = make_store()
        store.products["STK-0001"] = Product("STK-0001", "Stocked tap",
                                             "Plumbing", 6.0, 2.0, 5)
        self.assertEqual("archived", remove_product(store, "STK-0001"))

    # Mutant 9: `and not _has_stock_history` to `and _has_stock_history`
    def test_m9_history_blocks_delete(self):
        store = make_store()
        self.assertEqual("archived", remove_product(store, "HIS-0001"))
        self.assertIn("HIS-0001", store.products)

    # Mutant 10: `quantity == 0` to `quantity <= 0`
    def test_m10_negative_quantity(self):
        store = make_store()
        store.products["NEG-0001"] = Product("NEG-0001", "Negative tap",
                                             "Plumbing", 6.0, 2.0, -1)
        self.assertEqual("archived", remove_product(store, "NEG-0001"))

    # Mutant 11: `del store.products[sku]` to `pass`
    def test_m11_product_is_deleted(self):
        store = make_store()
        remove_product(store, "NEW-0001")
        self.assertNotIn("NEW-0001", store.products)

    # Mutant 12: `"archived"` to `"inactive"` in the status
    def test_m12_status_is_archived(self):
        store = make_store()
        remove_product(store, "PIP-0001")
        self.assertEqual("archived", store.products["PIP-0001"].status)
