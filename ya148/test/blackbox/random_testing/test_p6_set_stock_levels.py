"""P6 set_stock_levels - black-box: random testing (Lecture 9, Lab 9).

Tools: random module with a fixed seed, unittest, coverage.py.
"""
import random
import unittest

from stock_control.models import Product
from stock_control.products.levels import set_stock_levels
from stock_control.store import Store


def make_store():
    store = Store()
    store.products["BLT-0001"] = Product("BLT-0001", "Bolt", "Hardware",
                                         0.5, 0.2, 10)
    store.products["NUT-0001"] = Product("NUT-0001", "Nut", "Hardware",
                                         0.3, 0.1, 3)
    return store


SEED = 6006
RUNS = 300


def oracle(quantity, low, high, reorder):
    # written from the rules, not copied from the code
    if low < 0:
        return "error"
    if not low < high:
        return "error"
    if reorder not in range(low, high + 1):
        return "error"
    if quantity < low:
        return "warning"
    return "ok"


class TestSetStockLevelsRandom(unittest.TestCase):

    def test_random_levels_match_oracle(self):
        rng = random.Random(SEED)
        seen = set()
        for _ in range(RUNS):
            store = make_store()
            sku = rng.choice(["BLT-0001", "NUT-0001"])
            quantity = store.products[sku].quantity
            args = (rng.randint(-3, 15), rng.randint(-3, 25),
                    rng.randint(-3, 25))
            expected = oracle(quantity, *args)
            seen.add(expected)
            if expected == "error":
                with self.assertRaises(ValueError, msg=args):
                    set_stock_levels(store, sku, *args)
                self.assertEqual(0, store.products[sku].max_level)
                continue
            result = set_stock_levels(store, sku, *args)
            self.assertEqual(expected == "warning", result is not None,
                             msg=args)
            product = store.products[sku]
            self.assertEqual(args, (product.min_level, product.max_level,
                                    product.reorder_level))
        self.assertEqual({"error", "warning", "ok"}, seen)

    def test_random_unknown_skus_rejected(self):
        rng = random.Random(SEED)
        for _ in range(20):
            sku = f"X{rng.randint(0, 999):03d}"
            with self.assertRaises(ValueError):
                set_stock_levels(make_store(), sku, 1, 10, 5)
