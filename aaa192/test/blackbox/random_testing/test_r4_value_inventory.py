"""R4 value_inventory - black-box: random testing (seed 4)."""
import random
import string
import unittest

from aaa192.test.r4_fixtures import make_store
from stock_control.reporting.valuation import value_inventory


class TestValueInventoryRandom(unittest.TestCase):

    def setUp(self):
        self.random = random.Random(4)

    # random stock and cost, no batches -> quantity x cost
    def test_random_stock_without_batches(self):
        for _ in range(50):
            quantity = self.random.randint(-5, 100)
            cost = round(self.random.uniform(0, 50), 2)
            expected = round(max(quantity, 0) * cost, 2)
            for method in ("fifo", "average"):
                result = value_inventory(make_store(quantity, cost), method)
                self.assertEqual(expected, result["total"])

    # random method name -> ValueError
    def test_random_method_names(self):
        for _ in range(50):
            method = "".join(self.random.choices(string.ascii_letters, k=5))
            with self.assertRaises(ValueError):
                value_inventory(make_store(1), method)


if __name__ == "__main__":
    unittest.main()
