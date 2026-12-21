"""R7 slow_moving_report - white-box: branch coverage.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r7_fixtures import (TODAY, one_sale, shop_store,
                                     statuses)
from stock_control.reporting.reports import slow_moving_report


class TestSlowMovingBranchCoverage(unittest.TestCase):

    def test_checks(self):
        with self.assertRaises(ValueError):
            slow_moving_report(shop_store(), "2026-12-32")
        with self.assertRaises(ValueError):
            slow_moving_report(shop_store(), TODAY, slow_threshold=True)

    def test_archived_and_other_movements(self):
        store = one_sale(5, TODAY, "receive")
        self.assertEqual("not moving", statuses(store)[0][1])
        store.products["TLS-0001"].status = "archived"
        self.assertEqual([], statuses(store))

    def test_statuses(self):
        self.assertEqual(["not moving", "slow", "active"],
                         [s for _, s in statuses(shop_store())])


if __name__ == "__main__":
    unittest.main()
