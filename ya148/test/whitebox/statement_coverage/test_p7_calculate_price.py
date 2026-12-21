"""P7 calculate_price - white-box: statement coverage
(Lecture 10, coverage.py).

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


class TestCalculatePriceStatements(unittest.TestCase):

    def test_unknown_sku_raises(self):
        with self.assertRaises(ValueError):
            price("ZZZ-9999", 5)

    def test_zero_quantity_raises(self):
        with self.assertRaises(ValueError):
            price("BLT-0001", 0)

    def test_offer_price_is_used(self):
        self.assertEqual(8.0, price("BLT-0001", 1, 8.0))

    def test_fifty_items_get_ten_percent(self):
        self.assertEqual(9.0, price("BLT-0001", 50))

    def test_ten_items_get_five_percent(self):
        self.assertEqual(9.5, price("BLT-0001", 10))

    def test_cap_statement(self):
        self.assertEqual(7.5, price("BLT-0001", 50, 8.0))

    def test_cost_statement(self):
        self.assertEqual(9.8, price("NUT-0001", 50))
