"""R6 turnover_ratio - black-box: boundary value analysis.

Tools: unittest, coverage.py.
"""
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


if __name__ == "__main__":
    unittest.main()
