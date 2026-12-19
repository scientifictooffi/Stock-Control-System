"""R5 abc_classify - white-box: symbolic execution.

One test per leaf in docs/research/R5_abc_classify.md.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r5_fixtures import (TOOLS_SALES, classes, make_store,
                                     tools_store)
from stock_control.reporting.analysis import abc_classify


class TestAbcClassifySymbolicExecution(unittest.TestCase):

    # Symbolic: leaf L1, expected ValueError
    def test_leaf_l1(self):
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), TOOLS_SALES, a_limit=0)

    # Symbolic: leaf L2, expected ValueError
    def test_leaf_l2(self):
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), TOOLS_SALES, a_limit=90, b_limit=11)

    # Symbolic: leaf L3, expected ValueError
    def test_leaf_l3(self):
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), {"DRL-0001": -1})

    # Symbolic: leaf L4, expected []
    def test_leaf_l4(self):
        self.assertEqual([], abc_classify(make_store(), TOOLS_SALES))

    # Symbolic: leaf J1, expected ("NUT-0001", "C")
    def test_leaf_j1(self):
        self.assertEqual(("NUT-0001", "C"),
                         classes(tools_store(), TOOLS_SALES)[3])

    # Symbolic: leaf J2, expected ("DRL-0001", "A")
    def test_leaf_j2(self):
        self.assertEqual(("DRL-0001", "A"),
                         classes(tools_store(), TOOLS_SALES)[0])

    # Symbolic: leaf J3, expected ("SAW-0001", "B")
    def test_leaf_j3(self):
        self.assertEqual(("SAW-0001", "B"),
                         classes(tools_store(), TOOLS_SALES)[1])

    # Symbolic: leaf J4, expected ("TAP-0001", "C")
    def test_leaf_j4(self):
        self.assertEqual(("TAP-0001", "C"),
                         classes(tools_store(), TOOLS_SALES)[2])


if __name__ == "__main__":
    unittest.main()
