"""P7 calculate_price - white-box: concolic testing (Lecture 11, research).

Tools: unittest, coverage.py; iterations in docs/research.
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


class TestCalculatePriceConcolic(unittest.TestCase):

    def test_iteration_0b_negate_cost_at_seed(self):
        # No offer, QTY < 10, cap inactive. Only C changes from 4 to 10.25.
        store = make_store()
        store.products["BLT-0001"].cost = 10.25
        self.assertEqual(10.25, calculate_price(store, "BLT-0001", 5, TODAY))

    def test_iteration_0_seed(self):
        # seed: BLT-0001, 5, no offer follows the plain path
        self.assertEqual(10.0, price("BLT-0001", 5))

    def test_iteration_1_negate_quantity_below_ten(self):
        # Return to the original seed and cross the first bulk threshold.
        self.assertEqual(9.5, price("BLT-0001", 10))

    def test_iteration_2_negate_cost_check(self):
        # price < C: NUT-0001 costs 9.8, 9.5 < 9.8 with QTY = 10
        self.assertEqual(9.8, price("NUT-0001", 10))

    def test_iteration_3_negate_quantity_below_fifty(self):
        # QTY < 50 false: QTY = 50
        self.assertEqual(9.0, price("BLT-0001", 50))

    def test_iteration_4_negate_offer_check(self):
        # offer given and DAY inside START..END
        self.assertEqual(8.0, price("BLT-0001", 5, 8.0))

    def test_iteration_5_negate_cap_check(self):
        # price < 0.75 * P: needs an offer, offer 7.0
        self.assertEqual(7.5, price("BLT-0001", 5, 7.0))

    def test_iteration_6_negate_offer_dates(self):
        # offer given but DAY after END
        self.assertEqual(10.0, price("BLT-0001", 5, 8.0, "2026-12-31"))

    def test_iteration_7_negate_quantity_check(self):
        with self.assertRaises(ValueError):
            price("BLT-0001", 0)

    def test_iteration_8_negate_product_check(self):
        with self.assertRaises(ValueError):
            price("NOPE", 5)
