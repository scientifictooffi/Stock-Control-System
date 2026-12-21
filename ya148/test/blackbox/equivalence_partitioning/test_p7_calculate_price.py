"""P7 calculate_price - black-box: equivalence partitioning
(Lecture 8, Lab 8).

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


class TestCalculatePriceEquivalencePartitioning(unittest.TestCase):

    def test_unknown_sku_rejected(self):
        with self.assertRaises(ValueError):
            price("ZZZ-9999", 5)

    def test_zero_quantity_rejected(self):
        with self.assertRaises(ValueError):
            price("BLT-0001", 0)

    def test_negative_quantity_rejected(self):
        with self.assertRaises(ValueError):
            price("BLT-0001", -3)

    def test_small_order_pays_list_price(self):
        self.assertEqual(10.0, price("BLT-0001", 5))

    def test_medium_order_gets_five_percent(self):
        self.assertEqual(9.5, price("BLT-0001", 25))

    def test_large_order_gets_ten_percent(self):
        self.assertEqual(9.0, price("BLT-0001", 80))

    def test_offer_inside_dates_is_used(self):
        self.assertEqual(8.0, price("BLT-0001", 1, 8.0))

    def test_offer_outside_dates_is_ignored(self):
        self.assertEqual(10.0, price("BLT-0001", 1, 8.0, "2026-07-20"))

    def test_offer_and_bulk_are_combined(self):
        self.assertEqual(7.6, price("BLT-0001", 10, 8.0))

    def test_discount_is_capped_at_25_percent(self):
        self.assertEqual(7.5, price("BLT-0001", 50, 8.0))

    def test_price_never_below_cost(self):
        self.assertEqual(9.8, price("NUT-0001", 50))
