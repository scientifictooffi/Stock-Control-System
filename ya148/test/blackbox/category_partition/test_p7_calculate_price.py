"""P7 calculate_price - black-box: category partition (Lab 8, TSLGenerator).

Tools: TSLGenerator (frames), unittest, coverage.py.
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


# frames follow p7_calculate_price.tsl, one test per frame
# BLT-0001 has a low cost (4.0), NUT-0001 a high cost (9.8), list price 10.0
# the offer is 8.0 and runs from START to END
class TestCalculatePriceCategoryPartition(unittest.TestCase):

    def test_frame_unknown_product(self):
        with self.assertRaises(ValueError):
            price("ZZZ-9999", 5)

    def test_frame_zero_quantity(self):
        with self.assertRaises(ValueError):
            price("BLT-0001", 0)

    def test_frame_negative_quantity(self):
        with self.assertRaises(ValueError):
            price("BLT-0001", -5)

    def test_frame_small_no_offer_low_cost(self):
        self.assertEqual(10.0, price("BLT-0001", 3))

    def test_frame_small_no_offer_high_cost(self):
        self.assertEqual(10.0, price("NUT-0001", 3))

    def test_frame_small_active_offer_low_cost(self):
        self.assertEqual(8.0, price("BLT-0001", 3, 8.0))

    def test_frame_small_active_offer_high_cost(self):
        self.assertEqual(9.8, price("NUT-0001", 3, 8.0))

    def test_frame_small_expired_offer_low_cost(self):
        self.assertEqual(10.0, price("BLT-0001", 3, 8.0, "2026-08-01"))

    def test_frame_small_expired_offer_high_cost(self):
        self.assertEqual(10.0, price("NUT-0001", 3, 8.0, "2026-08-01"))

    def test_frame_medium_no_offer_low_cost(self):
        self.assertEqual(9.5, price("BLT-0001", 20))

    def test_frame_medium_no_offer_high_cost(self):
        self.assertEqual(9.8, price("NUT-0001", 20))

    def test_frame_medium_active_offer_low_cost(self):
        self.assertEqual(7.6, price("BLT-0001", 20, 8.0))

    def test_frame_medium_active_offer_high_cost(self):
        self.assertEqual(9.8, price("NUT-0001", 20, 8.0))

    def test_frame_medium_expired_offer_low_cost(self):
        self.assertEqual(9.5, price("BLT-0001", 20, 8.0, "2026-08-01"))

    def test_frame_medium_expired_offer_high_cost(self):
        self.assertEqual(9.8, price("NUT-0001", 20, 8.0, "2026-08-01"))

    def test_frame_large_no_offer_low_cost(self):
        self.assertEqual(9.0, price("BLT-0001", 60))

    def test_frame_large_no_offer_high_cost(self):
        self.assertEqual(9.8, price("NUT-0001", 60))

    def test_frame_large_active_offer_low_cost(self):
        self.assertEqual(7.5, price("BLT-0001", 60, 8.0))

    def test_frame_large_active_offer_high_cost(self):
        self.assertEqual(9.8, price("NUT-0001", 60, 8.0))

    def test_frame_large_expired_offer_low_cost(self):
        self.assertEqual(9.0, price("BLT-0001", 60, 8.0, "2026-08-01"))

    def test_frame_large_expired_offer_high_cost(self):
        self.assertEqual(9.8, price("NUT-0001", 60, 8.0, "2026-08-01"))
