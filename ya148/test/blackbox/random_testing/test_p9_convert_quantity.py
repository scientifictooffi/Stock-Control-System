"""P9 convert_quantity - black-box: random testing (Lecture 9, Lab 9).

Tools: random module with a fixed seed, unittest, coverage.py.
"""
import random
import unittest

from stock_control.models import Product
from stock_control.products.units import convert_quantity
from stock_control.store import Store


def make_store():
    store = Store()
    store.products["BLT-0001"] = Product("BLT-0001", "Bolt", "Hardware",
                                         2.5, 1.0, 100, box_size=12)
    store.products["NUT-0001"] = Product("NUT-0001", "Nut", "Hardware",
                                         1.5, 0.5, 100, box_size=1)
    store.products["ODD-0001"] = Product("ODD-0001", "Odd", "Hardware",
                                         1.0, 0.5, 100, box_size=0)
    return store


def convert(sku, quantity, from_unit, to_unit):
    return convert_quantity(make_store(), sku, quantity, from_unit, to_unit)


SEED = 9009
RUNS = 300


def oracle(quantity, size, from_unit, to_unit):
    # written from the rules, not copied from the code
    # returns None when a ValueError is expected
    if size < 1 or quantity < 1:
        return None
    if from_unit == to_unit:
        return quantity
    if from_unit == "box":
        return quantity * size
    if quantity % size == 0:
        return quantity // size
    return None


class TestConvertQuantityRandom(unittest.TestCase):

    def test_random_conversions_match_oracle(self):
        random.seed(SEED)
        for run in range(RUNS):
            size = random.randint(0, 24)
            quantity = random.randint(-5, 200)
            from_unit = random.choice(["each", "box"])
            to_unit = random.choice(["each", "box"])
            store = make_store()
            store.products["BLT-0001"].box_size = size
            expected = oracle(quantity, size, from_unit, to_unit)
            if expected is None:
                with self.assertRaises(ValueError):
                    convert_quantity(store, "BLT-0001", quantity,
                                     from_unit, to_unit)
            else:
                self.assertEqual(expected, convert_quantity(
                    store, "BLT-0001", quantity, from_unit, to_unit))

    def test_random_boxes_and_back(self):
        random.seed(SEED + 1)
        for run in range(RUNS):
            size = random.randint(1, 50)
            boxes = random.randint(1, 100)
            store = make_store()
            store.products["BLT-0001"].box_size = size
            items = convert_quantity(store, "BLT-0001", boxes, "box", "each")
            self.assertEqual(boxes * size, items)
            back = convert_quantity(store, "BLT-0001", items, "each", "box")
            self.assertEqual(boxes, back)

    def test_random_unknown_units_rejected(self):
        random.seed(SEED + 2)
        names = ["pallet", "", "BOX", "Each", "single", "carton"]
        for run in range(50):
            with self.assertRaises(ValueError):
                convert("BLT-0001", random.randint(1, 99),
                        random.choice(names), random.choice(["each", "box"]))
