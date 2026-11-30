"""R6 turnover_ratio - white-box: path coverage."""
import unittest

from aaa192.test.r6_fixtures import hammer_store, make_store, november
from stock_control.reporting.analysis import turnover_ratio


class TestTurnoverRatioPathCoverage(unittest.TestCase):

    def test_p1_bad_date(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "TLS-0001", "2026-02-30",
                           "2026-11-30")

    def test_p2_start_after_end(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "TLS-0001", "2026-11-30",
                           "2026-11-01")

    def test_p3_unknown_product(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "XYZ-9999", "2026-11-01",
                           "2026-11-30")

    def test_p4_average_zero(self):
        result = november(make_store(0))
        self.assertEqual("not available", result["turnover"])
        self.assertEqual("not available", result["days_of_stock"])

    def test_p5_no_sales(self):
        result = november(make_store(10))
        self.assertEqual(0, result["turnover"])
        self.assertEqual("not available", result["days_of_stock"])

    def test_p6_sales(self):
        result = november(hammer_store())
        self.assertEqual(1.2, result["turnover"])
        self.assertEqual(304, result["days_of_stock"])

    def test_p7_sale_after_end(self):
        result = turnover_ratio(hammer_store(), "TLS-0001", "2026-11-01",
                                "2026-11-10")
        self.assertEqual(0, result["cost_of_goods_sold"])


if __name__ == "__main__":
    unittest.main()
