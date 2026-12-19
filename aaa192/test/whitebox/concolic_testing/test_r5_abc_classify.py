"""R5 abc_classify - white-box: concolic testing.

One test per iteration in docs/research/R5_abc_classify.md.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r5_fixtures import (TOOLS_SALES, classes, make_store,
                                     tools_store)
from stock_control.reporting.analysis import abc_classify


class TestAbcClassifyConcolicTesting(unittest.TestCase):

    # Concolic: iteration 1, expected ValueError
    def test_it1(self):
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), TOOLS_SALES, a_limit=-80)

    # Concolic: iteration 2, expected ValueError
    def test_it2(self):
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), TOOLS_SALES, a_limit=80, b_limit=21)

    # Concolic: iteration 3, expected ValueError
    def test_it3(self):
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), {"SAW-0001": -10})

    # Concolic: iteration 4, expected []
    def test_it4(self):
        self.assertEqual([], abc_classify(make_store(), TOOLS_SALES))

    # Concolic: iteration 5, expected [("DRL-0001", "C")]
    def test_it5(self):
        one = make_store([("DRL-0001", 70.0)])
        self.assertEqual([("DRL-0001", "C")], classes(one, {}))

    # Concolic: iteration 6, expected [("DRL-0001", "A")]
    def test_it6(self):
        one = make_store([("DRL-0001", 70.0)])
        self.assertEqual([("DRL-0001", "A")], classes(one, {"DRL-0001": 1}))

    # Concolic: iteration 7, expected ["A", "B", "C", "C"]
    def test_it7(self):
        self.assertEqual(["A", "B", "C", "C"],
                         [c for _, c in classes(tools_store(), TOOLS_SALES)])


if __name__ == "__main__":
    unittest.main()
