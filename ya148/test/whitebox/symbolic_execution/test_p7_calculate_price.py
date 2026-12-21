"""P7 calculate_price - white-box: symbolic execution
(Lecture 11, research).

Tools: unittest, coverage.py; tree and path conditions in docs/research.
"""
import unittest

from stock_control.models import Product
from stock_control.products.pricing import calculate_price
from stock_control.store import Store


def make_store():
    store = Store()
    store.products["BLT-0001"] = Product("BLT-0001", "Bolt", "Hardware",
                                         10.0, 4.0, 100)
    store.products["NUT-0001"] = Product("NUT-0001", "Nut", "Hardware",
                                         10.0, 9.8, 100)
    store.products["BOX-0001"] = Product("BOX-0001", "Box", "Hardware",
                                         10.0, 8.0, 100)
    return store


TODAY = "2026-06-15"
START = "2026-06-01"
END = "2026-06-30"


def price(sku, quantity, offer=None, today=TODAY, start=START, end=END):
    if offer is None:
        return calculate_price(make_store(), sku, quantity, today)
    return calculate_price(make_store(), sku, quantity, today, offer, start,
                           end)


# Symbolic inputs: SKU, QTY, OFFER, START, END, DAY; list price P, cost C.
# Each test solves the path condition of one leaf, see
# docs/research/P7_calculate_price.md
class TestCalculatePriceSymbolic(unittest.TestCase):

    def test_leaf_sku_not_in_store(self):
        # PC: SKU not in PRODUCTS                -> SKU = "NOPE"
        with self.assertRaises(ValueError):
            price("NOPE", 1)

    def test_leaf_quantity_not_positive(self):
        # PC: SKU in PRODUCTS and QTY <= 0       -> QTY = 0
        with self.assertRaises(ValueError):
            price("BLT-0001", 0)

    def test_leaf_list_price(self):
        # PC: QTY > 0, no offer, QTY < 10        -> QTY = 1, price = P
        self.assertEqual(10.0, price("BLT-0001", 1))

    def test_leaf_five_percent(self):
        # PC: no offer, 10 <= QTY < 50           -> QTY = 10, 0.95 * P
        self.assertEqual(9.5, price("BLT-0001", 10))

    def test_leaf_ten_percent(self):
        # PC: no offer, QTY >= 50                -> QTY = 50, 0.90 * P
        self.assertEqual(9.0, price("BLT-0001", 50))

    def test_leaf_offer_price(self):
        # PC: OFFER given, START <= DAY <= END, QTY < 10 -> OFFER = 8
        self.assertEqual(8.0, price("BLT-0001", 1, 8.0))

    def test_leaf_offer_expired(self):
        # PC: OFFER given and DAY > END          -> back to P
        self.assertEqual(10.0, price("BLT-0001", 1, 8.0, "2027-01-01"))

    def test_leaf_cap(self):
        # PC: price < 0.75 * P                   -> OFFER = 8, QTY = 50
        self.assertEqual(7.5, price("BLT-0001", 50, 8.0))

    def test_leaf_cost(self):
        # PC: price >= 0.75 * P and price < C    -> C = 9.8, QTY = 10
        self.assertEqual(9.8, price("NUT-0001", 10))

    def test_leaf_cap_then_cost(self):
        # PC: price < 0.75 * P and 0.75 * P < C  -> C = 8, OFFER = 7
        self.assertEqual(8.0, price("BOX-0001", 1, 7.0))
