"""P7 calculate_price - black-box: random testing (Lecture 9, Lab 9).

Tools: random module with a fixed seed, unittest, coverage.py.
"""
import math
import random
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


SEED = 7007
RUNS = 300


def oracle(list_price, cost, quantity, offer, active):
    # written from the rules, not copied from the code
    base = offer if active else list_price
    if quantity >= 50:
        base = base * 0.90
    elif quantity >= 10:
        base = base * 0.95
    base = round(base, 2)
    # the floors are rounded up to the penny (rules 4 and 5 must hold)
    base = max(base, math.ceil(round(list_price * 0.75 * 100, 6)) / 100)
    return max(base, math.ceil(round(cost * 100, 6)) / 100)


class TestCalculatePriceRandom(unittest.TestCase):

    def test_random_orders_match_oracle(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            sku = rng.choice(["BLT-0001", "NUT-0001", "BOX-0001"])
            cost = make_store().products[sku].cost
            quantity = rng.randint(1, 120)
            offer = round(rng.uniform(5.0, 10.0), 2)
            today = rng.choice(["2026-05-20", START, TODAY, END,
                                "2026-07-09"])
            active = START <= today <= END
            result = price(sku, quantity, offer, today)
            self.assertEqual(oracle(10.0, cost, quantity, offer, active),
                             result, msg=(sku, quantity, offer, today))
            self.assertGreaterEqual(result, cost)
            self.assertGreaterEqual(result, 7.5)

    def test_random_bad_orders_rejected(self):
        rng = random.Random(SEED)
        for _ in range(20):
            with self.assertRaises(ValueError):
                price("BLT-0001", -rng.randint(0, 50))
            with self.assertRaises(ValueError):
                price(f"X{rng.randint(0, 999):03d}", 5)
