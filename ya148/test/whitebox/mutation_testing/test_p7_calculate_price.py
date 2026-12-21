"""P7 calculate_price - white-box: mutation testing (Lecture 10).

One test per hand-checked mutant in README.md (for P7) / README_pN.md,
each test fails when its mutant is applied. Tools: unittest, mutmut
commands in the README.
"""
import unittest

from stock_control.models import Product
from stock_control.products.pricing import calculate_price
from stock_control.store import Store


def make_store():
    store = Store()
    store.products["BLT-0001"] = Product("BLT-0001", "Bolt", "Hardware",
                                         10.0, 4.0, 100)
    store.products["BOX-0001"] = Product("BOX-0001", "Box", "Hardware",
                                         10.0, 8.0, 100)
    return store


TODAY = "2026-06-15"
START = "2026-06-01"
END = "2026-06-30"


def price(sku, quantity, offer=None, today=TODAY):
    return calculate_price(make_store(), sku, quantity, today, offer,
                           START, END)


class TestCalculatePriceMutants(unittest.TestCase):

    # Mutant 1: `quantity <= 0` to `quantity < 0`
    def test_m1_quantity_zero(self):
        with self.assertRaisesRegex(ValueError, "more than 0"):
            price("BLT-0001", 0)

    # Mutant 2: `quantity >= 50` to `quantity > 50`
    def test_m2_fifty_items(self):
        self.assertEqual(9.0, price("BLT-0001", 50))

    # Mutant 3: `quantity >= 10` to `quantity > 10`
    def test_m3_ten_items(self):
        self.assertEqual(9.5, price("BLT-0001", 10))

    # Mutant 4: `price * 0.90` to `price * 0.95`
    def test_m4_big_discount_rate(self):
        self.assertEqual(9.0, price("BLT-0001", 60))

    # Mutant 5: `price * 0.95` to `price * 0.90`
    def test_m5_small_discount_rate(self):
        self.assertEqual(9.5, price("BLT-0001", 20))

    # Mutant 6: `date.fromisoformat(offer_start) <= day` to `< day`
    def test_m6_offer_on_start_date(self):
        self.assertEqual(8.0, price("BLT-0001", 1, 8.0, today=START))

    # Mutant 7: `day <= date.fromisoformat(offer_end)` to `day <`
    def test_m7_offer_on_end_date(self):
        self.assertEqual(8.0, price("BLT-0001", 1, 8.0, today=END))

    # Mutant 8: `lowest = product.price * 0.75` to `* 0.80`
    def test_m8_discount_cap(self):
        self.assertEqual(7.5, price("BLT-0001", 1, 5.0))

    # Mutant 9: `round(price, 2)` to `price` (no rounding)
    def test_m9_price_is_rounded(self):
        self.assertEqual(9.49, price("BLT-0001", 10, 9.99))

    # Mutant 10: `price < lowest` to `price <= lowest`
    # Equivalent mutant: when the price equals the cap, setting it to the
    # cap gives the same number. The test only documents the boundary.
    def test_m10_equivalent_price_equal_to_cap(self):
        self.assertEqual(7.5, price("BLT-0001", 1, 7.5))

    # Mutant 11: `price < product.cost` to `price <= product.cost`
    # Equivalent mutant: when the price equals the cost, setting it to the
    # cost gives the same number. The test only documents the boundary.
    def test_m11_equivalent_price_equal_to_cost(self):
        self.assertEqual(8.0, price("BOX-0001", 1, 8.0))
