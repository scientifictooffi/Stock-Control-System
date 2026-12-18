"""P7 calculate_price - black-box: boundary value analysis
(Lecture 8, Lab 8)."""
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


class TestCalculatePriceBoundaries(unittest.TestCase):

    def test_quantity_zero(self):
        with self.assertRaises(ValueError):
            price("BLT-0001", 0)

    def test_quantity_one(self):
        self.assertEqual(10.0, price("BLT-0001", 1))

    def test_quantity_nine(self):
        self.assertEqual(10.0, price("BLT-0001", 9))

    def test_quantity_ten(self):
        self.assertEqual(9.5, price("BLT-0001", 10))

    def test_quantity_eleven(self):
        self.assertEqual(9.5, price("BLT-0001", 11))

    def test_quantity_forty_nine(self):
        self.assertEqual(9.5, price("BLT-0001", 49))

    def test_quantity_fifty(self):
        self.assertEqual(9.0, price("BLT-0001", 50))

    def test_quantity_fifty_one(self):
        self.assertEqual(9.0, price("BLT-0001", 51))

    def test_offer_on_first_day(self):
        self.assertEqual(8.0, price("BLT-0001", 1, 8.0, START))

    def test_offer_on_last_day(self):
        self.assertEqual(8.0, price("BLT-0001", 1, 8.0, END))

    def test_offer_day_before_start(self):
        self.assertEqual(10.0, price("BLT-0001", 1, 8.0, "2026-05-31"))

    def test_offer_day_after_end(self):
        self.assertEqual(10.0, price("BLT-0001", 1, 8.0, "2026-07-01"))

    def test_discount_exactly_25_percent(self):
        # offer 7.5 is already 25% off, nothing is added on top
        self.assertEqual(7.5, price("BLT-0001", 1, 7.5))

    def test_discount_just_over_25_percent(self):
        self.assertEqual(7.5, price("BLT-0001", 1, 7.4))

    def test_price_equal_to_cost(self):
        # 10.0 * 0.75 = 7.5 and BOX-0001 costs 8.0
        self.assertEqual(8.0, price("BOX-0001", 1, 8.0))

    def test_price_just_above_cost(self):
        self.assertEqual(8.5, price("BOX-0001", 1, 8.5))
