"""P3 remove_product - white-box: loop testing (Lecture 9).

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


def other_orders(store, count, status="sent"):
    for number in range(count):
        store.purchase_orders[f"PX-{number}"] = PurchaseOrder(
            f"PX-{number}", "SUP-1", [OrderLine("OTH-0001", 1, 1.0)], status)


# Loop A: _is_on_open_order, "for order in store.purchase_orders.values()".
# "continue" skips closed orders, "return True" leaves the loop early.
class TestRemoveProductOrdersLoop(unittest.TestCase):

    def test_zero_orders(self):
        store = make_store()
        store.purchase_orders.clear()
        self.assertEqual("deleted", remove_product(store, "ORD-0001"))

    def test_one_order_open_and_matching_exits_early(self):
        store = make_store()
        del store.purchase_orders["PO-2"]
        with self.assertRaises(ValueError):
            remove_product(store, "ORD-0001")

    def test_one_order_closed_continue(self):
        store = make_store()
        del store.purchase_orders["PO-1"]
        self.assertEqual("deleted", remove_product(store, "DON-0001"))

    def test_two_orders_match_in_second(self):
        store = make_store()
        store.purchase_orders["PO-2"].status = "sent"
        store.purchase_orders["PO-2"].lines[0].sku = "NEW-0001"
        with self.assertRaises(ValueError):
            remove_product(store, "NEW-0001")

    def test_two_orders_no_match(self):
        self.assertEqual("deleted", remove_product(make_store(), "NEW-0001"))

    def test_many_orders_no_match(self):
        store = make_store()
        other_orders(store, 50)
        self.assertEqual("deleted", remove_product(store, "NEW-0001"))

    def test_many_orders_match_is_the_last_one(self):
        store = make_store()
        del store.purchase_orders["PO-1"]
        other_orders(store, 50)
        store.purchase_orders["PX-LAST"] = PurchaseOrder(
            "PX-LAST", "SUP-1", [OrderLine("ORD-0001", 1, 1.0)], "sent")
        with self.assertRaises(ValueError):
            remove_product(store, "ORD-0001")

    def test_many_closed_orders_all_continue(self):
        store = make_store()
        del store.purchase_orders["PO-1"]
        other_orders(store, 50, "cancelled")
        self.assertEqual("deleted", remove_product(store, "NEW-0001"))


# Loop B: the inner "any(line.sku == sku for line in order.lines)" over the
# lines of an open order.
class TestRemoveProductLinesLoop(unittest.TestCase):

    def test_zero_lines(self):
        store = make_store()
        store.purchase_orders["PO-1"].lines = []
        self.assertEqual("deleted", remove_product(store, "ORD-0001"))

    def test_one_line_matching(self):
        with self.assertRaises(ValueError):
            remove_product(make_store(), "ORD-0001")

    def test_two_lines_match_in_second(self):
        store = make_store()
        store.purchase_orders["PO-1"].lines.insert(
            0, OrderLine("NEW-0001", 1, 1.0))
        with self.assertRaises(ValueError):
            remove_product(store, "ORD-0001")

    def test_two_lines_no_match(self):
        store = make_store()
        store.purchase_orders["PO-1"].lines.append(
            OrderLine("NEW-0001", 1, 1.0))
        self.assertEqual("deleted", remove_product(store, "DON-0001"))

    def test_many_lines_no_match(self):
        store = make_store()
        store.purchase_orders["PO-1"].lines = [
            OrderLine("OTH-0001", 1, 1.0) for _ in range(50)]
        self.assertEqual("deleted", remove_product(store, "ORD-0001"))

    def test_many_lines_match_is_the_last_one(self):
        store = make_store()
        lines = store.purchase_orders["PO-1"].lines
        lines[:0] = [OrderLine("OTH-0001", 1, 1.0) for _ in range(50)]
        with self.assertRaises(ValueError):
            remove_product(store, "ORD-0001")


# Loop C: _has_stock_history, "any(movement.sku == sku for movement in
# store.movements)", stops at the first movement of the sku.
class TestRemoveProductMovementsLoop(unittest.TestCase):

    def test_zero_movements(self):
        store = make_store()
        store.movements.clear()
        self.assertEqual("deleted", remove_product(store, "HIS-0001"))

    def test_one_movement_for_the_sku(self):
        store = make_store()
        del store.movements[2]
        del store.movements[1]
        self.assertEqual("archived", remove_product(store, "PIP-0001"))

    def test_one_movement_for_other_sku(self):
        store = make_store()
        del store.movements[2]
        del store.movements[1]
        self.assertEqual("deleted", remove_product(store, "NEW-0001"))

    def test_two_movements_match_in_second(self):
        store = make_store()
        store.movements.insert(0, Movement("MV-0", "NEW-0001", "receive", 1,
                                           "Main", "2026-11-01"))
        self.assertEqual("archived", remove_product(store, "NEW-0001"))

    def test_many_movements_no_match(self):
        store = make_store()
        for number in range(50):
            store.movements.append(Movement(f"MX-{number}", "PIP-0001",
                                            "receive", 1, "Main",
                                            "2026-11-05"))
        self.assertEqual("deleted", remove_product(store, "NEW-0001"))

    def test_many_movements_match_is_the_last_one(self):
        store = make_store()
        for number in range(50):
            store.movements.append(Movement(f"MX-{number}", "PIP-0001",
                                            "receive", 1, "Main",
                                            "2026-11-05"))
        store.movements.append(Movement("MX-LAST", "NEW-0001", "receive", 1,
                                        "Main", "2026-11-06"))
        self.assertEqual("archived", remove_product(store, "NEW-0001"))


# no fixed upper bound in the code, n = 20 is the chosen loop size
N = 20


class TestRemoveProductLoopSizeN(unittest.TestCase):

    def orders(self, count):
        # count open orders, only the last one holds the product
        store = make_store()
        del store.purchase_orders["PO-1"]
        other_orders(store, count - 1)
        store.purchase_orders["PX-LAST"] = PurchaseOrder(
            "PX-LAST", "SUP-1", [OrderLine("ORD-0001", 1, 1.0)], "sent")
        self.assertEqual(count + 1, len(store.purchase_orders))
        with self.assertRaises(ValueError):
            remove_product(store, "ORD-0001")
        self.assertIn("ORD-0001", store.products)

    def lines(self, count):
        store = make_store()
        store.purchase_orders["PO-1"].lines = (
            [OrderLine("OTH-0001", 1, 1.0) for _ in range(count - 1)]
            + [OrderLine("ORD-0001", 1, 1.0)])
        self.assertEqual(count, len(store.purchase_orders["PO-1"].lines))
        with self.assertRaises(ValueError):
            remove_product(store, "ORD-0001")
        self.assertIn("ORD-0001", store.products)

    def movements(self, count):
        store = make_store()
        for number in range(count - 1):
            store.movements.append(Movement(f"MX-{number}", "PIP-0001",
                                            "receive", 1, "Main",
                                            "2026-11-05"))
        store.movements.append(Movement("MX-LAST", "NEW-0001", "receive", 1,
                                        "Main", "2026-11-06"))
        self.assertEqual(count + 3, len(store.movements))
        self.assertEqual("archived", remove_product(store, "NEW-0001"))
        self.assertEqual("archived", store.products["NEW-0001"].status)

    def test_m_orders(self):
        self.orders(10)

    def test_n_minus_one_orders(self):
        self.orders(N - 1)

    def test_n_orders(self):
        self.orders(N)

    def test_n_plus_one_orders(self):
        self.orders(N + 1)

    def test_m_lines(self):
        self.lines(10)

    def test_n_minus_one_lines(self):
        self.lines(N - 1)

    def test_n_lines(self):
        self.lines(N)

    def test_n_plus_one_lines(self):
        self.lines(N + 1)

    def test_m_movements(self):
        self.movements(10)

    def test_n_minus_one_movements(self):
        self.movements(N - 1)

    def test_n_movements(self):
        self.movements(N)

    def test_n_plus_one_movements(self):
        self.movements(N + 1)
