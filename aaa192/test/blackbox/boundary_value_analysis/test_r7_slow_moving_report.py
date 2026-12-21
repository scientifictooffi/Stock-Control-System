"""R7 slow_moving_report - black-box: boundary value analysis.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r7_fixtures import TODAY, one_sale, statuses
from stock_control.reporting.reports import slow_moving_report


class TestSlowMovingBoundaryValues(unittest.TestCase):

    def test_sale_89_and_90_days_ago(self):
        self.assertEqual("slow", statuses(one_sale(1, "2026-09-13"))[0][1])
        self.assertEqual("not moving",
                         statuses(one_sale(1, "2026-09-12"))[0][1])

    def test_sales_on_the_threshold(self):
        self.assertEqual("slow", statuses(one_sale(4, TODAY))[0][1])
        self.assertEqual("active", statuses(one_sale(5, TODAY))[0][1])

    def test_limits_one_and_zero(self):
        self.assertEqual("active", statuses(one_sale(1, TODAY), days=1,
                                            slow_threshold=1)[0][1])
        with self.assertRaises(ValueError):
            slow_moving_report(one_sale(1, TODAY), TODAY, slow_threshold=0)


if __name__ == "__main__":
    unittest.main()
