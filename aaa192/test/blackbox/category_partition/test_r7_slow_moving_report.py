"""R7 slow_moving_report - black-box: category partition (CP).

Spec r7_slow_moving_report.tsl, 9 frames in r7_slow_moving_report.frames.txt.

Tools: TSLgenerator, unittest, coverage.py.
"""
import unittest

from aaa192.test.r7_fixtures import (TODAY, make_store, one_sale,
                                     statuses)
from stock_control.reporting.reports import slow_moving_report


class TestSlowMovingCategoryPartition(unittest.TestCase):

    # CP: frame 1, expected ValueError
    def test_frame_1(self):
        with self.assertRaises(ValueError):
            slow_moving_report(one_sale(1, TODAY), "2026/12/11")

    # CP: frame 2, expected ValueError
    def test_frame_2(self):
        with self.assertRaises(ValueError):
            slow_moving_report(one_sale(1, TODAY), TODAY, days=-90)

    # CP: frame 3, expected []
    def test_frame_3(self):
        self.assertEqual([], statuses(make_store(skus=())))

    # CP: frame 4, expected "not moving"
    def test_frame_4(self):
        self.assertEqual("not moving", statuses(make_store())[0][1])

    # CP: frame 5, expected "slow"
    def test_frame_5(self):
        self.assertEqual("slow", statuses(one_sale(2, "2026-11-01"))[0][1])

    # CP: frame 6, expected "active"
    def test_frame_6(self):
        self.assertEqual("active", statuses(one_sale(9, "2026-11-01"))[0][1])

    # CP: frame 7, expected "not moving"
    def test_frame_7(self):
        self.assertEqual("not moving",
                         statuses(make_store(), days=30)[0][1])

    # CP: frame 8, expected "slow"
    def test_frame_8(self):
        self.assertEqual("slow", statuses(one_sale(2, "2026-11-01"),
                                          days=60, slow_threshold=3)[0][1])

    # CP: frame 9, expected "active"
    def test_frame_9(self):
        self.assertEqual("active", statuses(one_sale(9, "2026-11-01"),
                                            days=60, slow_threshold=3)[0][1])


if __name__ == "__main__":
    unittest.main()
