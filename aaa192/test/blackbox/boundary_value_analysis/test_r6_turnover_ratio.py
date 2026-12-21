"""R6 turnover_ratio - black-box: boundary value analysis.

Tools: unittest, coverage.py.
"""
import random
import unittest

from aaa192.test.r6_fixtures import hammer_store
from stock_control.reporting.analysis import turnover_ratio


def sold_between(start, end):
    result = turnover_ratio(hammer_store(), "TLS-0001", start, end)
    return result["cost_of_goods_sold"]


class TestTurnoverRatioBoundaryValues(unittest.TestCase):

    def test_one_day_period(self):
        result = turnover_ratio(hammer_store(), "TLS-0001", "2026-11-20",
                                "2026-11-20")
        self.assertEqual(0.67, result["turnover"])
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "TLS-0001", "2026-11-21",
                           "2026-11-20")

    def test_sale_on_start_date(self):
        self.assertEqual(75, sold_between("2026-11-20", "2026-11-30"))
        self.assertEqual(0, sold_between("2026-11-21", "2026-11-30"))

    def test_sale_on_end_date(self):
        self.assertEqual(75, sold_between("2026-11-01", "2026-11-20"))
        self.assertEqual(0, sold_between("2026-11-01", "2026-11-19"))

    # random period before the sale (ends 1 to 18 Nov) -> 0 sold
    def test_random_low_period_before_the_sale(self):
        day = random.Random(1).randint(1, 18)
        self.assertEqual(0, sold_between("2026-11-01", f"2026-11-{day:02d}"))

    # random period around the sale (starts 1 to 19, ends 21 to 30) -> 75
    def test_random_mid_period_around_the_sale(self):
        rng = random.Random(2)
        start, end = rng.randint(1, 19), rng.randint(21, 30)
        self.assertEqual(75, sold_between(f"2026-11-{start:02d}",
                                          f"2026-11-{end:02d}"))

    # random period after the sale (starts 22 to 30 Nov) -> 0 sold
    def test_random_high_period_after_the_sale(self):
        day = random.Random(3).randint(22, 30)
        self.assertEqual(0, sold_between(f"2026-11-{day:02d}", "2026-11-30"))


if __name__ == "__main__":
    unittest.main()
