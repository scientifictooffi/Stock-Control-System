"""P7 calculate_price - black-box: boundary value analysis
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

    # regression tests: list price or cost with three decimals, the floor
    # must still hold after rounding to pennies (rules 4 and 5)
    def test_cap_with_three_decimal_list_price_rounds_up(self):
        store = make_store()
        store.products["ODD-0001"] = Product("ODD-0001", "Odd", "Hardware",
                                             10.03, 1.0, 100)
        # 10.03 * 0.75 = 7.5225, 7.52 would be over 25% off
        self.assertEqual(7.53, calculate_price(store, "ODD-0001", 1, TODAY,
                                               5.0, START, END))

    def test_cost_with_three_decimals_rounds_up(self):
        store = make_store()
        store.products["ODD-0002"] = Product("ODD-0002", "Odd", "Hardware",
                                             10.0, 9.804, 100)
        # 50 items give 9.0, below cost 9.804, 9.80 would be below cost
        self.assertEqual(9.81, calculate_price(store, "ODD-0002", 50, TODAY))

    def test_price_just_above_cap_still_rounds_to_nearest(self):
        store = make_store()
        store.products["ODD-0003"] = Product("ODD-0003", "Odd", "Hardware",
                                             10.03, 1.0, 100)
        # offer 7.53 is above the cap 7.5225, so it is charged as is
        self.assertEqual(7.53, calculate_price(store, "ODD-0003", 1, TODAY,
                                               7.53, START, END))

    # Lecture 8: random low value for quantity
    def test_random_low_quantity(self):
        with self.assertRaises(ValueError):
            price("BLT-0001", -57)

    # Lecture 8: random mid-range value for quantity
    def test_random_mid_quantity(self):
        self.assertEqual(9.5, price("BLT-0001", 27))

    # Lecture 8: random high value for quantity
    def test_random_high_quantity(self):
        self.assertEqual(9.0, price("BLT-0001", 7654321))

    # Lecture 8: random low value for offer_price
    def test_random_low_offer_price(self):
        # below the 25% cap, so the cap 7.5 is charged
        self.assertEqual(7.5, price("BLT-0001", 1, -57))

    # Lecture 8: random mid-range value for offer_price
    def test_random_mid_offer_price(self):
        self.assertEqual(8.35, price("BLT-0001", 1, 8.35))

    # Lecture 8: random high value for offer_price
    def test_random_high_offer_price(self):
        self.assertEqual(123.45, price("BLT-0001", 1, 123.45))
