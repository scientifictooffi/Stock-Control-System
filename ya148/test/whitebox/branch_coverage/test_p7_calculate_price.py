"""P7 calculate_price - white-box: branch coverage (Lecture 10, coverage.py).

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


class TestCalculatePriceBranches(unittest.TestCase):

    # decision 1: product is None
    def test_product_missing_true(self):
        with self.assertRaises(ValueError):
            price("NOPE", 5)

    def test_product_missing_false(self):
        self.assertEqual(10.0, price("BLT-0001", 5))

    # decision 2: quantity <= 0
    def test_quantity_not_positive_true(self):
        with self.assertRaises(ValueError):
            price("BLT-0001", -1)

    def test_quantity_not_positive_false(self):
        self.assertEqual(10.0, price("BLT-0001", 1))

    # decision 3: offer given and today inside the dates
    def test_offer_applies_true(self):
        self.assertEqual(8.0, price("BLT-0001", 1, 8.0))

    def test_offer_applies_false_no_offer(self):
        self.assertEqual(10.0, price("BLT-0001", 1))

    def test_offer_applies_false_wrong_dates(self):
        self.assertEqual(10.0, price("BLT-0001", 1, 8.0, "2027-01-01"))

    # decision 4: quantity >= 50
    def test_fifty_true(self):
        self.assertEqual(9.0, price("BLT-0001", 50))

    # decision 5: quantity >= 10 (only reached when quantity < 50)
    def test_ten_true(self):
        self.assertEqual(9.5, price("BLT-0001", 49))

    def test_ten_false(self):
        self.assertEqual(10.0, price("BLT-0001", 9))

    # decision 6: price < lowest allowed by the 25% cap
    def test_cap_true(self):
        self.assertEqual(7.5, price("BLT-0001", 10, 7.0))

    def test_cap_false(self):
        self.assertEqual(7.6, price("BLT-0001", 10, 8.0))

    # decision 7: price < cost
    def test_cost_true(self):
        self.assertEqual(9.8, price("NUT-0001", 10))

    def test_cost_false(self):
        self.assertEqual(9.5, price("BLT-0001", 10))
