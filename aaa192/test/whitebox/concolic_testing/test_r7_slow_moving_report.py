"""R7 slow_moving_report - white-box: concolic testing.

One test per iteration in docs/research/R7_slow_moving_report.md.
"""
import unittest

from aaa192.test.r7_fixtures import (TODAY, make_store, one_sale,
                                     shop_store, statuses)
from stock_control.reporting.reports import slow_moving_report


class TestSlowMovingConcolicTesting(unittest.TestCase):

    def test_it1(self):
        with self.assertRaises(ValueError):
            slow_moving_report(shop_store(), "11 Dec")

    def test_it2(self):
        with self.assertRaises(ValueError):
            slow_moving_report(shop_store(), TODAY, days=-1)

    def test_it3(self):
        self.assertEqual([], statuses(make_store(skus=())))

    def test_it4(self):
        store = make_store()
        store.products["TLS-0001"].status = "archived"
        self.assertEqual([], statuses(store))

    def test_it5(self):
        self.assertEqual("not moving", statuses(make_store())[0][1])

    def test_it6(self):
        self.assertEqual("not moving",
                         statuses(one_sale(3, "2026-06-01"))[0][1])

    def test_it7(self):
        self.assertEqual("slow", statuses(one_sale(3, "2026-12-01"))[0][1])

    def test_it8(self):
        self.assertEqual("active", statuses(one_sale(10, "2026-12-01"))[0][1])


if __name__ == "__main__":
    unittest.main()
