"""R6 turnover_ratio - black-box: equivalence partitioning.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r6_fixtures import hammer_store, make_store, november
from stock_control.reporting.analysis import turnover_ratio


class TestTurnoverRatioEquivalencePartitioning(unittest.TestCase):

    def test_valid_period(self):
        result = november(hammer_store())
        self.assertEqual(1.2, result["turnover"])
        self.assertEqual(304, result["days_of_stock"])

    def test_average_stock_zero(self):
        result = november(make_store(0))
        self.assertEqual("not available", result["turnover"])
        self.assertEqual("not available", result["days_of_stock"])

    def test_wrong_date(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "TLS-0001", "1 Nov", "2026-11-30")

    def test_start_after_end(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "TLS-0001", "2026-11-30",
                           "2026-11-01")

    def test_unknown_product(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "XYZ-9999", "2026-11-01",
                           "2026-11-30")


if __name__ == "__main__":
    unittest.main()
