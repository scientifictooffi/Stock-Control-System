"""R6 turnover_ratio - white-box: symbolic execution.

One test per leaf in docs/research/R6_turnover_ratio.md.
"""
import unittest

from aaa192.test.r6_fixtures import hammer_store, make_store, november
from stock_control.models import Movement
from stock_control.reporting.analysis import _change, turnover_ratio


def move(kind, quantity):
    return Movement("MV0001", "TLS-0001", kind, quantity, "WH1", "2026-11-10")


class TestTurnoverRatioSymbolicExecution(unittest.TestCase):

    def test_leaf_l1(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "TLS-0001", "x", "2026-11-30")

    def test_leaf_l2(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "TLS-0001", "2026-11-01", "x")

    def test_leaf_l3(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "TLS-0001", "2026-11-30",
                           "2026-11-01")

    def test_leaf_l4(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "XYZ-9999", "2026-11-01",
                           "2026-11-30")

    def test_leaf_l5(self):
        self.assertEqual("not available", november(make_store(0))
                         ["turnover"])

    def test_leaf_l6(self):
        result = november(make_store(10))
        self.assertEqual(0, result["turnover"])
        self.assertEqual("not available", result["days_of_stock"])

    def test_leaf_l7(self):
        result = november(hammer_store())
        self.assertEqual(1.2, result["turnover"])
        self.assertEqual(304, result["days_of_stock"])

    def test_leaves_c1_c2_c3(self):
        self.assertEqual(4, _change(move("receive", 4)))
        self.assertEqual(-4, _change(move("issue", 4)))
        self.assertEqual(0, _change(move("transfer in", 4)))


if __name__ == "__main__":
    unittest.main()
