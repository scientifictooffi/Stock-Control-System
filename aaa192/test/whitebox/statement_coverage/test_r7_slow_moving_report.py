"""R7 slow_moving_report - white-box: statement coverage."""
import unittest

from aaa192.test.r7_fixtures import TODAY, shop_store, statuses
from stock_control.reporting.reports import slow_moving_report


class TestSlowMovingStatementCoverage(unittest.TestCase):

    def test_errors(self):
        with self.assertRaises(ValueError):
            slow_moving_report(shop_store(), "")
        with self.assertRaises(ValueError):
            slow_moving_report(shop_store(), TODAY, days=1.5)

    def test_every_status(self):
        self.assertEqual([("DRL-0001", "not moving"), ("SAW-0001", "slow"),
                          ("TLS-0001", "active")], statuses(shop_store()))

    def test_archived_left_out(self):
        store = shop_store()
        store.products["DRL-0001"].status = "archived"
        self.assertEqual([("SAW-0001", "slow"), ("TLS-0001", "active")],
                         statuses(store))


if __name__ == "__main__":
    unittest.main()
