"""R6 turnover_ratio - white-box: symbolic execution.

One test per leaf in docs/research/R6_turnover_ratio.md.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r6_fixtures import hammer_store, make_store, november
from stock_control.models import Movement
from stock_control.reporting.analysis import _change, turnover_ratio


def move(kind, quantity):
    return Movement("MV0001", "TLS-0001", kind, quantity, "WH1", "2026-11-10")


class TestTurnoverRatioSymbolicExecution(unittest.TestCase):

    # Symbolic: leaf L1, expected ValueError
    def test_leaf_l1(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "TLS-0001", "x", "2026-11-30")

    # Symbolic: leaf L2, expected ValueError
    def test_leaf_l2(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "TLS-0001", "2026-11-01", "x")

    # Symbolic: leaf L3, expected ValueError
    def test_leaf_l3(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "TLS-0001", "2026-11-30",
                           "2026-11-01")

    # Symbolic: leaf L4, expected ValueError
    def test_leaf_l4(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "XYZ-9999", "2026-11-01",
                           "2026-11-30")

    # Symbolic: leaf L5, expected "not available"
    def test_leaf_l5(self):
        self.assertEqual("not available", november(make_store(0))
                         ["turnover"])

    # Symbolic: leaf L6, expected 0, "not available"
    def test_leaf_l6(self):
        result = november(make_store(10))
        self.assertEqual(0, result["turnover"])
        self.assertEqual("not available", result["days_of_stock"])

    # Symbolic: leaf L7, expected 1.2, 304
    def test_leaf_l7(self):
        result = november(hammer_store())
        self.assertEqual(1.2, result["turnover"])
        self.assertEqual(304, result["days_of_stock"])

    # D6 = F: a movement of another product is skipped
    def test_d6_false_other_product(self):
        store = make_store(10, 1.0)
        store.movements.append(Movement("MV0001", "TLS-0002", "issue", 4,
                                        "WH1", "2026-11-10"))
        self.assertEqual(10, november(store)["average_stock_value"])

    # D7 = T: 5 sold after E, so opening and closing were 15
    def test_d7_true_after_end(self):
        store = make_store(10, 1.0, [("issue", 5, "2026-12-05")])
        self.assertEqual(15, november(store)["average_stock_value"])

    # D8 = F: 5 sold before S is skipped
    def test_d8_false_before_start(self):
        store = make_store(10, 1.0, [("issue", 5, "2026-10-31")])
        self.assertEqual(10, november(store)["average_stock_value"])

    # Symbolic: leaves C1 C2 C3, expected 4, -4, 0
    def test_leaves_c1_c2_c3(self):
        self.assertEqual(4, _change(move("receive", 4)))
        self.assertEqual(-4, _change(move("issue", 4)))
        self.assertEqual(0, _change(move("transfer in", 4)))


if __name__ == "__main__":
    unittest.main()
