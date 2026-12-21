"""R7 slow_moving_report - black-box: boundary value analysis.

Tools: unittest, coverage.py.
"""
import random
import unittest
from datetime import date, timedelta

from aaa192.test.r7_fixtures import TODAY, one_sale, statuses
from stock_control.reporting.reports import slow_moving_report


def days_ago(days):
    return (date.fromisoformat(TODAY) - timedelta(days=days)).isoformat()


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

    # random low value: a sale dated after today (1 to 30 days) is not
    # counted -> not moving
    def test_random_low_sale_after_today(self):
        day = days_ago(-random.Random(1).randint(1, 30))
        self.assertEqual("not moving", statuses(one_sale(1, day))[0][1])

    # random mid-range value: a sale 1 to 88 days ago -> slow
    def test_random_mid_sale_inside_90_days(self):
        day = days_ago(random.Random(2).randint(1, 88))
        self.assertEqual("slow", statuses(one_sale(1, day))[0][1])

    # random high value: a sale 91 to 365 days ago -> not moving
    def test_random_high_sale_older_than_90_days(self):
        day = days_ago(random.Random(3).randint(91, 365))
        self.assertEqual("not moving", statuses(one_sale(1, day))[0][1])


if __name__ == "__main__":
    unittest.main()
