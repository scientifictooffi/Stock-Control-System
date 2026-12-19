"""R7 slow_moving_report - white-box: condition testing.

A = checked is None, B = checked.isoformat() != value (A or B),
C = days not whole above 0, D = slow limit not whole above 0 (C or D),
E = archived, F = same sku, G = sale (F and G), H = age 0 or more,
I = age below days (H and I), J = nothing sold, K = sold below slow limit

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r7_fixtures import (TODAY, make_store, one_sale,
                                     statuses)
from stock_control.reporting.reports import slow_moving_report


class TestSlowMovingConditionTesting(unittest.TestCase):

    # Condition: conditions A and B, expected ValueError
    def test_a_b(self):
        with self.assertRaises(ValueError):
            slow_moving_report(make_store(), "today")
        with self.assertRaises(ValueError):
            slow_moving_report(make_store(), "20261211")

    # Condition: conditions C and D, expected ValueError
    def test_c_d(self):
        with self.assertRaises(ValueError):
            slow_moving_report(make_store(), TODAY, days=0)
        with self.assertRaises(ValueError):
            slow_moving_report(make_store(), TODAY, slow_threshold=-1)

    # Condition: condition E, expected []
    def test_e(self):
        store = make_store()
        store.products["TLS-0001"].status = "archived"
        self.assertEqual([], statuses(store))

    # Condition: conditions F and G, expected "not moving"
    def test_f_g(self):
        store = one_sale(5, TODAY)
        store.movements[0].sku = "SAW-0001"
        self.assertEqual("not moving", statuses(store)[0][1])
        self.assertEqual("not moving",
                         statuses(one_sale(5, TODAY, "receive"))[0][1])

    # Condition: conditions H and I, expected "not moving", "active"
    def test_h_i(self):
        self.assertEqual("not moving",
                         statuses(one_sale(5, "2026-12-20"))[0][1])
        self.assertEqual("not moving",
                         statuses(one_sale(5, "2026-08-01"))[0][1])
        self.assertEqual("active", statuses(one_sale(5, TODAY))[0][1])

    # Condition: conditions J and K, expected "slow"
    def test_j_k(self):
        self.assertEqual("slow", statuses(one_sale(4, TODAY))[0][1])


if __name__ == "__main__":
    unittest.main()
