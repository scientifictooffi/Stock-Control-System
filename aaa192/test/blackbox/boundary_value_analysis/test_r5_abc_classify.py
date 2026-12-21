"""R5 abc_classify - black-box: boundary value analysis.

Tools: unittest, coverage.py.
"""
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


if __name__ == "__main__":
    unittest.main()
