"""R5 abc_classify - black-box: boundary value analysis.

Tools: unittest, coverage.py.
"""
import random
import unittest

from aaa192.test.r5_fixtures import TOOLS_SALES, classes, tools_store
from stock_control.reporting.analysis import abc_classify


class TestAbcClassifyBoundaryValues(unittest.TestCase):

    def test_limits_add_up_to_100(self):
        self.assertEqual(4, len(abc_classify(tools_store(), TOOLS_SALES,
                                             a_limit=85, b_limit=15)))
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), TOOLS_SALES, a_limit=86, b_limit=15)

    def test_a_limit_on_the_line(self):
        sales = {"DRL-0001": 4, "SAW-0001": 28}
        self.assertEqual("B", classes(tools_store(), sales,
                                      a_limit=50)[1][1])
        self.assertEqual("A", classes(tools_store(), sales,
                                      a_limit=51)[1][1])

    def test_sales_zero_and_one(self):
        self.assertEqual("C", dict(classes(tools_store(), {
            "DRL-0001": 1, "SAW-0001": 0}))["SAW-0001"])
        self.assertEqual("B", dict(classes(tools_store(), {
            "DRL-0001": 1, "SAW-0001": 1}))["SAW-0001"])

    # random low limit below 0 (-50 to -1) -> ValueError
    def test_random_low_limit(self):
        a_limit = random.Random(1).randint(-50, -1)
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), TOOLS_SALES, a_limit=a_limit)

    # random mid-range limit (20 to 60) -> accepted, 4 lines
    def test_random_mid_limit(self):
        a_limit = random.Random(2).randint(20, 60)
        self.assertEqual(4, len(abc_classify(tools_store(), TOOLS_SALES,
                                             a_limit=a_limit)))

    # random high limit, total above 100 (86 to 200 with b 15) -> ValueError
    def test_random_high_limit(self):
        a_limit = random.Random(3).randint(86, 200)
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), TOOLS_SALES, a_limit=a_limit)


if __name__ == "__main__":
    unittest.main()
