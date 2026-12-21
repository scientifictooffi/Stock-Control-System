"""R7 slow_moving_report - white-box: path coverage.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r7_fixtures import (TODAY, make_store, one_sale,
                                     shop_store, statuses)
from stock_control.reporting.reports import slow_moving_report


class TestSlowMovingPathCoverage(unittest.TestCase):

    def test_error_paths(self):
        with self.assertRaises(ValueError):
            slow_moving_report(shop_store(), None)
        with self.assertRaises(ValueError):
            slow_moving_report(shop_store(), TODAY, days="90")

    def test_no_products(self):
        self.assertEqual([], statuses(make_store(skus=())))

    def test_archived_path(self):
        store = make_store()
        store.products["TLS-0001"].status = "archived"
        self.assertEqual([], statuses(store))

    def test_movement_paths(self):
        self.assertEqual("not moving",
                         statuses(one_sale(5, TODAY, "receive"))[0][1])
        self.assertEqual("not moving",
                         statuses(one_sale(5, "2026-01-01"))[0][1])
        self.assertEqual("slow", statuses(one_sale(1, TODAY))[0][1])
        self.assertEqual("active", statuses(one_sale(5, TODAY))[0][1])


if __name__ == "__main__":
    unittest.main()
