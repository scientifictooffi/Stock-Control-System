"""R7 slow_moving_report - white-box: symbolic execution.

One test per leaf in docs/research/R7_slow_moving_report.md.
"""
import unittest

from aaa192.test.r7_fixtures import (TODAY, make_store, one_sale,
                                     statuses)
from stock_control.reporting.reports import slow_moving_report


class TestSlowMovingSymbolicExecution(unittest.TestCase):

    def test_leaf_l1(self):
        with self.assertRaises(ValueError):
            slow_moving_report(make_store(), "11/12/2026")

    def test_leaf_l2(self):
        with self.assertRaises(ValueError):
            slow_moving_report(make_store(), TODAY, days=0)

    def test_leaf_l3(self):
        self.assertEqual([], statuses(make_store(skus=())))

    def test_leaf_j1(self):
        store = make_store()
        store.products["TLS-0001"].status = "archived"
        self.assertEqual([], statuses(store))

    def test_leaf_m1(self):
        self.assertEqual("not moving",
                         statuses(one_sale(5, TODAY, "receive"))[0][1])

    def test_leaf_m2(self):
        self.assertEqual("not moving",
                         statuses(one_sale(5, "2026-09-12"))[0][1])

    def test_leaf_m3(self):
        self.assertEqual("active", statuses(one_sale(5, "2026-09-13"))[0][1])

    def test_leaf_s1(self):
        self.assertEqual("not moving", statuses(make_store())[0][1])

    def test_leaf_s2(self):
        self.assertEqual("slow", statuses(one_sale(4, TODAY))[0][1])

    def test_leaf_s3(self):
        self.assertEqual("active", statuses(one_sale(5, TODAY))[0][1])


if __name__ == "__main__":
    unittest.main()
