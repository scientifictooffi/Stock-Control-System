"""P7 calculate_price - white-box: condition testing (Lecture 9).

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


class TestCalculatePriceConditions(unittest.TestCase):

    def test_missing_product(self):
        with self.assertRaisesRegex(ValueError, "does not exist"):
            price("MISSING", 1)

    def test_no_offer_short_circuits_both_date_parsers(self):
        result = calculate_price(make_store(), "BLT-0001", 1, TODAY,
                                 None, "invalid", "invalid")
        self.assertEqual(10.0, result)

    def test_future_start_short_circuits_end_parser(self):
        self.assertEqual(
            10.0, price("BLT-0001", 1, 8.0, TODAY, END, "invalid"))

    # offer_price is not None and start <= today <= end
    # (A = offer given, B = start <= today, C = today <= end)
    # (T, T, T) -> offer used
    # (F, -, -) -> list price, dates are not even looked at
    # (T, F, -) -> list price, end date is not evaluated
    # (T, T, F) -> list price, today is after the end
    def test_offer_all_true_ttt(self):
        self.assertEqual(8.0, price("BLT-0001", 1, 8.0))

    def test_no_offer_f(self):
        self.assertEqual(10.0, price("BLT-0001", 1))

    def test_before_start_tft(self):
        self.assertEqual(10.0, price("BLT-0001", 1, 8.0, "2026-05-01"))

    def test_after_end_ttf(self):
        self.assertEqual(10.0, price("BLT-0001", 1, 8.0, "2026-09-01"))

    # quantity <= 0: (0) -> T, (1) -> F
    def test_quantity_zero(self):
        with self.assertRaises(ValueError):
            price("BLT-0001", 0)

    def test_quantity_one(self):
        self.assertEqual(10.0, price("BLT-0001", 1))

    # quantity >= 50: (50) -> T, (49) -> F
    def test_quantity_fifty(self):
        self.assertEqual(9.0, price("BLT-0001", 50))

    def test_quantity_forty_nine(self):
        self.assertEqual(9.5, price("BLT-0001", 49))

    # quantity >= 10 (elif): (10) -> T, (9) -> F
    def test_quantity_ten(self):
        self.assertEqual(9.5, price("BLT-0001", 10))

    def test_quantity_nine(self):
        self.assertEqual(10.0, price("BLT-0001", 9))

    # price < lowest: (7.4 < 7.5) -> T, (7.5 < 7.5) -> F
    def test_price_below_cap(self):
        self.assertEqual(7.5, price("BLT-0001", 1, 7.4))

    def test_price_equal_to_cap(self):
        self.assertEqual(7.5, price("BLT-0001", 1, 7.5))

    # price < cost: (7.9 < 8.0) -> T, (8.0 < 8.0) -> F
    def test_price_below_cost(self):
        self.assertEqual(8.0, price("BOX-0001", 1, 7.9))

    def test_price_equal_to_cost(self):
        self.assertEqual(8.0, price("BOX-0001", 1, 8.0))
