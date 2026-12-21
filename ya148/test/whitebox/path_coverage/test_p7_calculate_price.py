"""P7 calculate_price - white-box: path coverage (Lecture 9, basis paths).

Tools: unittest, coverage.py.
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


# Two checks end the function early, after that the function has 4 decisions
# in a row: offer (2 ways) x bulk (3 ways) x cap (2) x cost (2) = 24 paths.
# With list price 10.00 the cap cannot bind without an offer (6 paths).
# Cost may exceed list price. That leaves 18 paths plus 2 early exits.
# BLT-0001 cost 4.0, NUT-0001 cost 9.8, BOX-0001 cost 8.0, list price 10.0
# Each test is a different (offer, bulk band, cap, cost) sequence. The offer
# for NUT-0001 with 50 items is 9.0 (0.9 * 8.0 = 7.2 would also hit the cap).
class TestCalculatePricePaths(unittest.TestCase):

    def test_path_no_offer_no_bulk_cost_above_list(self):
        # No offer, QTY < 10, cap inactive. Only C changes from 4 to 10.25.
        store = make_store()
        store.products["BLT-0001"].cost = 10.25
        self.assertEqual(10.25, calculate_price(store, "BLT-0001", 5, TODAY))

    def test_path_missing_product(self):
        with self.assertRaises(ValueError):
            price("NOPE", 5)

    def test_path_quantity_not_positive(self):
        with self.assertRaises(ValueError):
            price("BLT-0001", 0)

    # no offer, no cap
    def test_path_plain_price(self):
        self.assertEqual(10.0, price("BLT-0001", 1))

    def test_path_plain_five_percent(self):
        self.assertEqual(9.5, price("BLT-0001", 10))

    def test_path_plain_ten_percent(self):
        self.assertEqual(9.0, price("BLT-0001", 50))

    def test_path_plain_five_percent_cost(self):
        self.assertEqual(9.8, price("NUT-0001", 10))

    def test_path_plain_ten_percent_cost(self):
        self.assertEqual(9.8, price("NUT-0001", 50))

    # offer, no cap
    def test_path_offer_only(self):
        self.assertEqual(8.0, price("BLT-0001", 1, 8.0))

    def test_path_offer_five_percent(self):
        self.assertEqual(7.6, price("BLT-0001", 10, 8.0))

    def test_path_offer_ten_percent(self):
        self.assertEqual(8.1, price("BLT-0001", 50, 9.0))

    def test_path_offer_only_cost(self):
        self.assertEqual(9.8, price("NUT-0001", 1, 8.0))

    def test_path_offer_five_percent_cost(self):
        self.assertEqual(9.8, price("NUT-0001", 10, 8.0))

    def test_path_offer_ten_percent_cost(self):
        self.assertEqual(9.8, price("NUT-0001", 50, 9.0))

    # offer and cap, cost not reached
    def test_path_offer_cap(self):
        self.assertEqual(7.5, price("BLT-0001", 1, 7.0))

    def test_path_offer_five_percent_cap(self):
        self.assertEqual(7.5, price("BLT-0001", 10, 7.6))

    def test_path_offer_ten_percent_cap(self):
        self.assertEqual(7.5, price("BLT-0001", 50, 8.0))

    # offer, cap and then cost
    def test_path_offer_cap_cost(self):
        self.assertEqual(8.0, price("BOX-0001", 1, 7.0))

    def test_path_offer_five_percent_cap_cost(self):
        self.assertEqual(8.0, price("BOX-0001", 10, 7.6))

    def test_path_offer_ten_percent_cap_cost(self):
        self.assertEqual(8.0, price("BOX-0001", 50, 8.0))
