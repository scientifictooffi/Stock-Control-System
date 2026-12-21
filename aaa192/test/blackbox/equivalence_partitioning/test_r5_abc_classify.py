"""R5 abc_classify - black-box: equivalence partitioning.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r5_fixtures import (TOOLS_SALES, classes, make_store,
                                     tools_store)
from stock_control.reporting.analysis import abc_classify


class TestAbcClassifyEquivalencePartitioning(unittest.TestCase):

    def test_tools_store(self):
        self.assertEqual([("DRL-0001", "A"), ("SAW-0001", "B"),
                          ("TAP-0001", "C"), ("NUT-0001", "C")],
                         classes(tools_store(), TOOLS_SALES))

    def test_nothing_sold(self):
        self.assertEqual(["C", "C", "C", "C"],
                         [c for _, c in classes(tools_store(), {})])

    def test_empty_store(self):
        self.assertEqual([], abc_classify(make_store(), TOOLS_SALES))

    def test_limit_not_above_zero(self):
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), TOOLS_SALES, a_limit=0)

    def test_negative_sales(self):
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), {"DRL-0001": -1})


if __name__ == "__main__":
    unittest.main()
