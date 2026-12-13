"""R7 slow_moving_report - black-box: random testing (seed 7)."""
import random
import unittest

from aaa192.test.r7_fixtures import TODAY, one_sale, statuses
from stock_control.reporting.reports import slow_moving_report


class TestSlowMovingRandom(unittest.TestCase):

    def setUp(self):
        self.random = random.Random(7)

    def test_random_sales_today(self):
        for _ in range(50):
            sold = self.random.randint(1, 20)
            expected = "slow" if sold < 5 else "active"
            self.assertEqual(expected, statuses(one_sale(sold, TODAY))[0][1])

    def test_random_limits(self):
        for _ in range(50):
            days = self.random.randint(-100, 0)
            with self.assertRaises(ValueError):
                slow_moving_report(one_sale(1, TODAY), TODAY, days=days)


if __name__ == "__main__":
    unittest.main()
