"""R6 turnover_ratio - black-box: random testing (seed 6)."""
import random
import string
import unittest

from aaa192.test.r6_fixtures import make_store, november
from stock_control.reporting.analysis import turnover_ratio


class TestTurnoverRatioRandom(unittest.TestCase):

    def setUp(self):
        self.random = random.Random(6)

    def test_random_stock_without_sales(self):
        for _ in range(50):
            quantity = self.random.randint(0, 100)
            cost = round(self.random.uniform(0.5, 50), 2)
            result = november(make_store(quantity, cost))
            expected = 0.0 if quantity > 0 else "not available"
            self.assertEqual(expected, result["turnover"])
            self.assertEqual("not available", result["days_of_stock"])

    def test_random_dates(self):
        for _ in range(50):
            text = "".join(self.random.choices(string.ascii_letters, k=8))
            with self.assertRaises(ValueError):
                turnover_ratio(make_store(1), "TLS-0001", text, "2026-11-30")


if __name__ == "__main__":
    unittest.main()
