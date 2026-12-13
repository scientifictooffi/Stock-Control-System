"""R7 slow_moving_report - white-box: loop testing (0, 1 and many)."""
import unittest

from aaa192.test.r7_fixtures import (make_store, one_sale, shop_store,
                                     statuses)


class TestSlowMovingLoopTesting(unittest.TestCase):

    def test_no_products_or_sales(self):
        self.assertEqual([], statuses(make_store(skus=())))
        self.assertEqual("not moving", statuses(make_store())[0][1])

    def test_one_sale(self):
        self.assertEqual("slow", statuses(one_sale(2, "2026-12-01"))[0][1])

    def test_many_products_and_sales(self):
        self.assertEqual(3, len(statuses(shop_store())))


if __name__ == "__main__":
    unittest.main()
