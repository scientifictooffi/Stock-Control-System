"""R7 slow_moving_report - black-box: equivalence partitioning.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r7_fixtures import TODAY, shop_store, statuses
from stock_control.reporting.reports import slow_moving_report


class TestSlowMovingEquivalencePartitioning(unittest.TestCase):

    def test_shop_store(self):
        self.assertEqual([("DRL-0001", "not moving"), ("SAW-0001", "slow"),
                          ("TLS-0001", "active")], statuses(shop_store()))

    def test_changed_limits(self):
        self.assertEqual([("DRL-0001", "slow"), ("SAW-0001", "slow"),
                          ("TLS-0001", "active")],
                         statuses(shop_store(), days=365, slow_threshold=4))

    def test_wrong_date(self):
        with self.assertRaises(ValueError):
            slow_moving_report(shop_store(), "11 Dec")

    def test_limit_not_above_zero(self):
        with self.assertRaises(ValueError):
            slow_moving_report(shop_store(), TODAY, days=0)


if __name__ == "__main__":
    unittest.main()
