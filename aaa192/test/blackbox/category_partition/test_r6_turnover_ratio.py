"""R6 turnover_ratio - black-box: category partition (CP).

Spec r6_turnover_ratio.tsl, 6 frames in r6_turnover_ratio.frames.txt.

Tools: TSLgenerator, unittest, coverage.py.
"""
import unittest

from aaa192.test.r6_fixtures import hammer_store, make_store, november
from stock_control.reporting.analysis import turnover_ratio


class TestTurnoverRatioCategoryPartition(unittest.TestCase):

    # CP: frame 1, expected ValueError
    def test_frame_1(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "TLS-0001", "2026-11-30",
                           "2026-11-01")

    # CP: frame 2, expected ValueError
    def test_frame_2(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "TLS-0001", "2026/11/01",
                           "2026-11-30")

    # CP: frame 3, expected ValueError
    def test_frame_3(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "XYZ-9999", "2026-11-01",
                           "2026-11-30")

    # CP: frame 4, expected "not available"
    def test_frame_4(self):
        self.assertEqual("not available", november(make_store(0))
                         ["turnover"])

    # CP: frame 5, expected 0, "not available"
    def test_frame_5(self):
        result = november(make_store(10))
        self.assertEqual(0, result["turnover"])
        self.assertEqual("not available", result["days_of_stock"])

    # CP: frame 6, expected 1.2, 304
    def test_frame_6(self):
        result = november(hammer_store())
        self.assertEqual(1.2, result["turnover"])
        self.assertEqual(304, result["days_of_stock"])


if __name__ == "__main__":
    unittest.main()
