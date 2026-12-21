"""R5 abc_classify - white-box: branch coverage.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r5_fixtures import (TOOLS_SALES, classes, make_store,
                                     tools_store)
from stock_control.reporting.analysis import abc_classify


class TestAbcClassifyBranchCoverage(unittest.TestCase):

    def test_limit_checks(self):
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), TOOLS_SALES, b_limit=0)
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), TOOLS_SALES, a_limit=95, b_limit=10)

    def test_sales_check(self):
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), {"SAW-0001": "ten"})

    def test_no_products(self):
        self.assertEqual([], abc_classify(make_store(), TOOLS_SALES))

    def test_class_branches(self):
        self.assertEqual(["A", "B", "C", "C"],
                         [c for _, c in classes(tools_store(), TOOLS_SALES)])


if __name__ == "__main__":
    unittest.main()
