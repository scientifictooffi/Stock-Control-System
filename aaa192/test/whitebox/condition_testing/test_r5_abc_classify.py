"""R5 abc_classify - white-box: condition testing.

A = a_limit not a number above 0, B = b_limit not a number above 0
(A or B), C = a_limit + b_limit > 100, D = sales not a number 0 or more,
E = sales value is 0, F = value before < a_limit,
G = value before < a_limit + b_limit
"""
import unittest

from aaa192.test.r5_fixtures import (TOOLS_SALES, classes, make_store,
                                     tools_store)
from stock_control.reporting.analysis import abc_classify


class TestAbcClassifyConditionTesting(unittest.TestCase):

    def test_a_b(self):
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), TOOLS_SALES, a_limit=-1)
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), TOOLS_SALES, b_limit=False)

    def test_c(self):
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), TOOLS_SALES, a_limit=81, b_limit=20)
        self.assertEqual(4, len(abc_classify(tools_store(), TOOLS_SALES)))

    def test_d(self):
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), {"DRL-0001": None})

    def test_e(self):
        self.assertEqual([("DRL-0001", "C")],
                         classes(make_store([("DRL-0001", 70.0)]), {}))

    def test_f_g(self):
        self.assertEqual(["A", "B", "C", "C"],
                         [c for _, c in classes(tools_store(), TOOLS_SALES)])


if __name__ == "__main__":
    unittest.main()
