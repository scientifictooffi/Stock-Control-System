"""R6 turnover_ratio - white-box: condition testing.

A = checked is None, B = checked.isoformat() != value (A or B),
C = start > end, D = product is None, E = same sku, F = date > end,
G = date >= start, H = issue, I = average != 0, J = ratio != 0,
K = type in (receive, IN, adjust), L = type in (issue, expired)
"""
import unittest

from aaa192.test.r6_fixtures import hammer_store, make_store, november
from stock_control.models import Movement
from stock_control.reporting.analysis import turnover_ratio


def check(start, end="2026-11-30", sku="TLS-0001"):
    return turnover_ratio(hammer_store(), sku, start, end)


class TestTurnoverRatioConditionTesting(unittest.TestCase):

    def test_a_true(self):
        with self.assertRaises(ValueError):
            check("1 Nov")

    def test_a_false_b_true(self):
        with self.assertRaises(ValueError):
            check("20261101")

    def test_c_true(self):
        with self.assertRaises(ValueError):
            check("2026-11-30", "2026-11-01")

    def test_d_true(self):
        with self.assertRaises(ValueError):
            check("2026-11-01", sku="XYZ-9999")

    def test_sales(self):
        self.assertEqual(1.2, check("2026-11-01")["turnover"])

    def test_e_false(self):
        store = make_store(10)
        store.movements.append(Movement("MV0001", "TLS-0002", "issue", 4,
                                        "WH1", "2026-11-10"))
        self.assertEqual(0, november(store)["turnover"])

    def test_f_true(self):
        self.assertEqual(0, check("2026-11-01", "2026-11-10")
                         ["cost_of_goods_sold"])

    def test_g_false(self):
        self.assertEqual(0, check("2026-11-21")["cost_of_goods_sold"])

    def test_i_false(self):
        self.assertEqual("not available", november(make_store(0))
                         ["turnover"])

    def test_j_false(self):
        self.assertEqual("not available", november(make_store(10))
                         ["days_of_stock"])

    def test_k_false_l_false(self):
        store = make_store(10, 5.0, [("transfer out", 4, "2026-11-10")])
        self.assertEqual(50, november(store)["average_stock_value"])


if __name__ == "__main__":
    unittest.main()
