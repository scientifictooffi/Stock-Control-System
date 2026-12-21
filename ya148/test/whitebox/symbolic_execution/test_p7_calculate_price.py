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
# One test per leaf of the tree, see docs/research/P7_calculate_price.md
# (P = 10, BLT-0001 C=4, NUT-0001 C=9.8, BOX-0001 C=8, DAY inside the dates)
class TestCalculatePriceSymbolic(unittest.TestCase):

    def test_leaf_L20_no_offer_cost_above_list(self):
        # No offer, QTY < 10, cap inactive. Only C changes from 4 to 10.25.
        store = make_store()
        store.products["BLT-0001"].cost = 10.25
        self.assertEqual(10.25, calculate_price(store, "BLT-0001", 5, TODAY))

    def test_leaf_L1_sku_not_in_store(self):
        # PC: SKU not in PRODUCTS -> SKU = "NOPE"
        with self.assertRaises(ValueError):
            price("NOPE", 1)

    def test_leaf_L2_quantity_not_positive(self):
        # PC: SKU in PRODUCTS and QTY <= 0 -> QTY = 0
        with self.assertRaises(ValueError):
            price("BLT-0001", 0)

    def test_leaf_L3_no_offer_list(self):
        # PC: no offer, QTY < 10, P >= C
        self.assertEqual(10.0, price("BLT-0001", 1))

    def test_leaf_L4_no_offer_five(self):
        # PC: no offer, 10 <= QTY < 50, 0.95P >= C
        self.assertEqual(9.5, price("BLT-0001", 10))

    def test_leaf_L5_no_offer_ten(self):
        # PC: no offer, QTY >= 50, 0.9P >= C
        self.assertEqual(9.0, price("BLT-0001", 50))

    def test_leaf_L6_no_offer_five_cost(self):
        # PC: no offer, 10 <= QTY < 50, 0.95P < C
        self.assertEqual(9.8, price("NUT-0001", 10))

    def test_leaf_L7_no_offer_ten_cost(self):
        # PC: no offer, QTY >= 50, 0.9P < C
        self.assertEqual(9.8, price("NUT-0001", 50))

    def test_leaf_L8_offer_plain(self):
        # PC: offer in dates, QTY < 10, OFFER >= 0.75P,
        # OFFER >= C
        self.assertEqual(8.0, price("BLT-0001", 1, 8.0))

    def test_leaf_L9_offer_five(self):
        # PC: offer, 10 <= QTY < 50, 0.95*OFFER >= 0.75P
        self.assertEqual(7.6, price("BLT-0001", 10, 8.0))

    def test_leaf_L10_offer_ten(self):
        # PC: offer, QTY >= 50, 0.9*OFFER >= 0.75P
        self.assertEqual(8.1, price("BLT-0001", 50, 9.0))

    def test_leaf_L11_offer_cost(self):
        # PC: offer, QTY < 10, OFFER < C
        self.assertEqual(9.8, price("NUT-0001", 1, 8.0))

    def test_leaf_L12_offer_five_cost(self):
        # PC: offer, 10 <= QTY < 50, 0.75P <= 0.95*OFFER < C
        self.assertEqual(9.8, price("NUT-0001", 10, 8.0))

    def test_leaf_L13_offer_ten_cost(self):
        # PC: offer, QTY >= 50, 0.75P <= 0.9*OFFER < C
        self.assertEqual(9.8, price("NUT-0001", 50, 9.0))

    def test_leaf_L14_offer_cap(self):
        # PC: offer, QTY < 10, OFFER < 0.75P, 0.75P >= C
        self.assertEqual(7.5, price("BLT-0001", 1, 7.0))

    def test_leaf_L15_offer_five_cap(self):
        # PC: offer, 10 <= QTY < 50, 0.95*OFFER < 0.75P
        self.assertEqual(7.5, price("BLT-0001", 10, 7.6))

    def test_leaf_L16_offer_ten_cap(self):
        # PC: offer, QTY >= 50, 0.9*OFFER < 0.75P
        self.assertEqual(7.5, price("BLT-0001", 50, 8.0))

    def test_leaf_L17_offer_cap_cost(self):
        # PC: offer, QTY < 10, OFFER < 0.75P < C
        self.assertEqual(8.0, price("BOX-0001", 1, 7.0))

    def test_leaf_L18_offer_five_cap_cost(self):
        # PC: offer, 10 <= QTY < 50, 0.95*OFFER < 0.75P < C
        self.assertEqual(8.0, price("BOX-0001", 10, 7.6))

    def test_leaf_L19_offer_ten_cap_cost(self):
        # PC: offer, QTY >= 50, 0.9*OFFER < 0.75P < C
        self.assertEqual(8.0, price("BOX-0001", 50, 8.0))
